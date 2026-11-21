"""Build the offline EKS teaching guide from the actual project files."""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[1]
e = html.escape

# Every Terraform resource block must have a plain-language explanation.
# Fields: title, what, why, important settings, connections, verification.
LESSONS = {
    'aws_vpc.lab': (
        'VPC: your private AWS network',
        'Creates one Virtual Private Cloud. Think of it as the boundary around the network addresses used by your cluster.',
        'The EKS cluster interfaces, worker and pod networking need an address space in your AWS account.',
        [('cidr_block = "10.60.0.0/16"', 'The network address range. /16 gives 65,536 total IPv4 addresses; subnet reservations reduce usable addresses.'),
         ('enable_dns_support = true', 'Enables the VPC DNS resolver, needed for name resolution.'),
         ('enable_dns_hostnames = true', 'Enables DNS hostnames for resources that support them.'),
         ('tags.Name', 'A readable label in the Console; the VPC ID remains the real identifier.')],
        'Both aws_subnet.public objects and aws_route_table.public reference this VPC ID.',
        'VPC Console > Your VPCs: find classroom-eks-vpc and verify 10.60.0.0/16 and both DNS options.'),
    'aws_internet_gateway.lab': (
        'Internet Gateway: the VPC internet doorway',
        'Creates an Internet Gateway and attaches it to this VPC.',
        'The public worker needs outbound access to registries and AWS public endpoints without a NAT Gateway.',
        [('vpc_id', 'Attaches the gateway to aws_vpc.lab. A gateway alone does not make every subnet public.'),
         ('tags.Name', 'Labels this doorway so it is easy to identify.')],
        'The default route in aws_route_table.public points to this gateway.',
        'VPC Console > Internet gateways: verify it is attached to the project VPC.'),
    'aws_subnet.public': (
        'Public subnets: two network sections in two zones',
        'Creates TWO subnet objects using the keys a and b. They occupy different availability zones in the same VPC.',
        'EKS requires at least two eligible subnets across different availability zones, even though this lab has one worker.',
        [('for_each = local.public_subnets', 'Runs the resource once for a and once for b: aws_subnet.public["a"] and ["b"].'),
         ('vpc_id', 'Places each subnet in the project VPC.'),
         ('availability_zone = each.value.az', 'Uses one of the two selected eligible standard availability zones.'),
         ('cidr_block = each.value.cidr', 'Subnet a gets 10.60.1.0/24; subnet b gets 10.60.2.0/24. A /24 has 256 total IPv4 addresses, of which AWS reserves five.'),
         ('map_public_ip_on_launch = true', 'Allows instances launched here to receive public IPv4 addresses. This supports outbound internet from the worker.'),
         ('kubernetes.io/role/elb = "1"', 'Marks the subnets for external load-balancer discovery. This tag does NOT create a load balancer.')],
        'Both subnets feed the cluster and managed node group; route-table associations connect them to the public route table.',
        'VPC Console > Subnets: verify two different AZs, the /24 ranges, and public IPv4 assignment. One worker occupies only one of them at a time.'),
    'aws_route_table.public': (
        'Route table: directions for outgoing traffic',
        'Creates one route table with a default IPv4 route to the Internet Gateway.',
        'A public address is not sufficient by itself. Traffic also needs a route out of the subnet.',
        [('vpc_id', 'Creates the route table in the project VPC.'),
         ('route.cidr_block = "0.0.0.0/0"', 'Matches IPv4 destinations outside more specific routes. It is a routing destination, NOT an inbound permission.'),
         ('route.gateway_id', 'Sends that traffic through aws_internet_gateway.lab.'),
         ('Local VPC route', 'AWS automatically includes a local route for the VPC address range; Terraform does not need to declare it.')],
        'aws_route_table_association.public applies this same table to both public subnets.',
        'VPC Console > Route tables > Routes: 0.0.0.0/0 points to the project igw-* ID.'),
    'aws_route_table_association.public': (
        'Route associations: give both subnets their directions',
        'Creates TWO links: subnet a to the public route table, and subnet b to the same route table.',
        'Creating a route table does not automatically associate it with these subnets. These explicit links make the intended routes take effect.',
        [('for_each = aws_subnet.public', 'Creates one association for each of the two subnet objects.'),
         ('subnet_id = each.value.id', 'Selects the subnet for this particular association.'),
         ('route_table_id', 'Selects the single public route table.')],
        'The cluster has an explicit depends_on for these associations so the public network is prepared before cluster creation.',
        'Open each subnet > Route table: both should show the project table and its Internet Gateway route.'),
    'aws_iam_role.cluster': (
        'Cluster IAM role: permission badge for the EKS service',
        'Creates an IAM role whose trust policy permits the EKS AWS service to assume it.',
        'EKS needs AWS permissions to manage the cluster-related infrastructure on your behalf.',
        [('name_prefix', 'AWS/Terraform adds a unique suffix to the readable control-role prefix.'),
         ('assume_role_policy', 'A trust policy answers WHO may assume this role.'),
         ('Principal.Service = "eks.amazonaws.com"', 'Trusts the EKS service, rather than your laptop or the EC2 worker.'),
         ('Action = "sts:AssumeRole"', 'Allows that trusted service to obtain temporary credentials for the role.'),
         ('jsonencode(...)', 'Converts the Terraform object into valid JSON for IAM.')],
        'The cluster policy attachment adds permissions, then aws_eks_cluster.lab uses this role ARN.',
        'IAM Console > Roles > the control role > Trust relationships: EKS is the trusted service.'),
    'aws_iam_role_policy_attachment.cluster': (
        'Cluster policy attachment: actions the EKS role may perform',
        'Attaches the existing AWS-managed AmazonEKSClusterPolicy policy to the cluster role. It does not create a new policy.',
        'Trust alone lets the service assume a role; this permission policy grants the AWS actions that role may perform.',
        [('role', 'Selects aws_iam_role.cluster by name.'),
         ('policy_arn', 'Selects the AWS-managed AmazonEKSClusterPolicy permission policy.')],
        'The EKS cluster explicitly waits for this attachment, not just for the empty IAM role.',
        'IAM role > Permissions: AmazonEKSClusterPolicy appears as an attached policy.'),
    'aws_iam_role.node': (
        'Node IAM role: permission badge for the EC2 worker',
        'Creates a separate IAM role trusted by the EC2 service.',
        'The worker needs its own permissions to participate in EKS and pull images. The control-plane role and worker role have different jobs.',
        [('name_prefix', 'Creates a unique role name beginning with the cluster node prefix.'),
         ('Principal.Service = "ec2.amazonaws.com"', 'Allows EC2 to assume this role.'),
         ('sts:AssumeRole', 'Uses temporary role credentials rather than embedding access keys in the node.')],
        'Three policy attachments add worker permissions. aws_eks_node_group.single receives the role ARN; the managed service handles the instance profile.',
        'IAM Console > the node role: verify EC2 trust. EC2 instance details show the corresponding instance profile.'),
    'aws_iam_role_policy_attachment.node': (
        'Worker policy attachments: three different permissions',
        'Creates THREE policy attachments on the same worker role, one for each name in the set.',
        'The worker, registry access and pod network each need AWS permissions. These attachments are not three extra IAM roles.',
        [('for_each = toset([...])', 'Uses policy names as stable keys and avoids duplicate attachments.'),
         ('AmazonEKSWorkerNodePolicy', 'Allows worker-related AWS operations used by the node.'),
         ('AmazonEC2ContainerRegistryPullOnly', 'Allows image pulls from Amazon ECR; it does not grant image push permissions.'),
         ('AmazonEKS_CNI_Policy', 'Allows the VPC CNI to manage pod networking resources such as network interfaces and IP assignments.'),
         ('role = aws_iam_role.node.name', 'Attaches all three policies to the worker role. For production, separate CNI permissions using an appropriate workload identity.')],
        'The managed node group waits until all three attachments exist.',
        'IAM node role > Permissions: all three named managed policies are attached.'),
    'aws_eks_access_entry.local_admin': (
        'Access entry: recognize your local IAM identity',
        'Registers one existing IAM user or role as an identity the cluster can authenticate.',
        'Creating the cluster or reaching its endpoint is not sufficient for local kubectl access. EKS must recognize your IAM identity.',
        [('cluster_name', 'Targets this EKS cluster.'),
         ('principal_arn', 'The existing IAM role/user behind your local AWS profile. It is NOT the node role and NOT a temporary STS session ARN.'),
         ('type = "STANDARD"', 'Creates a standard access entry for a user/role, rather than a worker-node access entry.'),
         ('lifecycle.precondition', 'Checks that this simple lab grants access to an identity in the same AWS account used for deployment.')],
        'The access policy association gives this recognized identity Kubernetes permissions. EKS separately handles the managed node group role entry in API authentication mode.',
        'EKS Console > cluster > Access: locate your exact IAM principal ARN. Authentication identifies WHO you are; the next resource determines WHAT you may do.'),
    'aws_eks_access_policy_association.local_admin': (
        'Access policy association: allow cluster administration',
        'Associates AmazonEKSClusterAdminPolicy with your EKS access entry at cluster scope.',
        'An identity can be recognized yet still lack permission to list nodes or deploy an application. This association grants the lab administrator access.',
        [('principal_arn', 'Selects the identity already registered by aws_eks_access_entry.local_admin.'),
         ('policy_arn', 'An EKS cluster-access policy, NOT an IAM managed policy attachment.'),
         ('access_scope.type = "cluster"', 'Grants broad Kubernetes administration across this whole training cluster, not only the demo namespace.')],
        'Local kubectl requests use this authorization after AWS token authentication. Your IAM identity also needs eks:DescribeCluster for update-kubeconfig.',
        'EKS > Access > your entry > Associated access policies: AmazonEKSClusterAdminPolicy has cluster scope.'),
    'aws_eks_cluster.lab': (
        'EKS cluster: AWS manages the Kubernetes control plane',
        'Creates the managed Kubernetes API and control-plane service. It does NOT create the EC2 worker by itself.',
        'The API accepts deployment requests, tracks desired state and coordinates the cluster. AWS runs the control plane; your node runs the application pods.',
        [('name / version / role_arn', 'Sets the readable cluster name, Kubernetes minor version and EKS service role.'),
         ('bootstrap_self_managed_addons = false', 'Avoids bootstrapping self-managed copies of the addons that this project explicitly manages as EKS addons.'),
         ('authentication_mode = "API"', 'Uses EKS access entries for IAM-to-Kubernetes access.'),
         ('bootstrap_cluster_creator_admin_permissions = false', 'Does not rely on implicit creator administrator access; the project creates an explicit access entry.'),
         ('support_type = "STANDARD"', 'Opts out of extended support. AWS may auto-upgrade at the end of standard support; this is not an instruction to keep the old version forever.'),
         ('subnet_ids', 'Gives EKS two eligible subnets for cluster network interfaces.'),
         ('endpoint_private_access = true', 'Lets the worker reach the API privately within the VPC.'),
         ('endpoint_public_access = true', 'Lets your laptop reach the API over the internet.'),
         ('public_access_cidrs', 'Restricts public API connections to your public IPv4/32. This does not replace IAM authentication.'),
         ('depends_on', 'Waits for the service-role policy attachment and both public route-table associations.')],
        'Managed addons, the node group and local access entry reference this cluster. EKS also creates a cluster security group and managed network interfaces.',
        'EKS Console: cluster is ACTIVE, correct Kubernetes version, private endpoint enabled, public endpoint limited to your /32.'),
    'aws_eks_addon.network': (
        'Networking addons: pod IPs and Service routing',
        'Creates TWO EKS-managed addon records: vpc-cni and kube-proxy. Their Kubernetes components run on workers when workers are available.',
        'VPC CNI supplies pod networking. kube-proxy handles Kubernetes Service routing on the node. They solve different parts of networking.',
        [('for_each = toset(["vpc-cni", "kube-proxy"])', 'Creates a separate managed addon for each name.'),
         ('addon_version', 'Selects a compatible version read by data.aws_eks_addon_version.core.'),
         ('resolve_conflicts_on_create = "OVERWRITE"', 'Lets the managed addon replace conflicting existing configuration at creation.'),
         ('resolve_conflicts_on_update = "OVERWRITE"', 'Lets addon updates overwrite conflicting configuration; manual addon customization may be replaced.')],
        'The node group explicitly waits for these addon resources. CNI uses the permissions attached to the node role in this small lab.',
        'EKS > Add-ons: both exist. After the worker joins, kubectl get daemonsets -n kube-system shows aws-node and kube-proxy.'),
    'aws_eks_node_group.single': (
        'Managed node group: the one computer that runs your pods',
        'Creates one EKS managed node group backed by an Auto Scaling group. The configured steady-state desired, minimum and maximum worker count is one.',
        'The control plane needs worker capacity on which to schedule CoreDNS and the sample application.',
        [('node_role_arn', 'Gives the EC2 worker the worker IAM role, not the EKS cluster role.'),
         ('subnet_ids', 'Allows the worker to launch in either subnet. It does not launch one worker per subnet.'),
         ('version / ami_type', 'Matches the Kubernetes version and uses an EKS-optimized Amazon Linux 2023 x86 image.'),
         ('capacity_type = "ON_DEMAND"', 'Uses predictable On-Demand capacity, not interruptible Spot capacity.'),
         ('instance_types = [var.node_instance_type]', 'Defaults to one t3.small worker with 2 GiB memory.'),
         ('disk_size = 20', 'Sets a 20 GiB root volume for the worker; it is not a persistent volume claim for application data.'),
         ('desired_size / min_size / max_size = 1', 'Requests one worker in normal operation. Managed update workflows can temporarily create additional instances.'),
         ('max_unavailable = 1', 'An update may make the only worker unavailable, so applications can have downtime.'),
         ('depends_on', 'Waits for the worker role policy attachments and the two networking addons.')],
        'EKS manages its Auto Scaling group, EC2 launch/bootstrap configuration and instances. CoreDNS creation waits for the node group.',
        'EKS > Compute: node group ACTIVE. kubectl get nodes shows one Ready worker. EC2 Console shows the worker instance.'),
    'aws_eks_addon.dns': (
        'CoreDNS addon: names for Kubernetes Services',
        'Installs the EKS-managed CoreDNS addon. Its DNS server pods run on the worker.',
        'Applications can resolve Kubernetes Service names such as hello.demo.svc.cluster.local instead of hard-coding changing IP addresses.',
        [('addon_name = "coredns"', 'Chooses the Kubernetes DNS addon.'),
         ('addon_version', 'Reads a compatible version for the cluster minor version.'),
         ('resolve_conflicts_on_create / update', 'Uses EKS-managed configuration when there are conflicts.'),
         ('depends_on = [aws_eks_node_group.single]', 'Waits until worker capacity exists before creating an addon that needs running DNS pods.')],
        'Runs inside Kubernetes on the worker, rather than on your laptop or as a separate EC2 DNS server.',
        'kubectl get deployment coredns -n kube-system and kubectl get pods -n kube-system show DNS capacity ready. Two CoreDNS pods still use the same one worker.'),
}

def inline(text):
    text = e(text)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)

def code(text):
    return '<pre><code>' + e(text.rstrip()) + '</code></pre>'

def table(rows, headings=('Setting', 'Simple explanation')):
    return '<div class="table"><table><thead><tr>' + ''.join('<th>' + e(x) + '</th>' for x in headings) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + inline(x) + '</td>' for x in row) + '</tr>' for row in rows) + '</tbody></table></div>'

def block(text, kind, name, label):
    match = re.search(r'^' + kind + r' "' + re.escape(name) + r'" "' + re.escape(label) + r'" \{.*?^\}', text, re.M | re.S)
    assert match, (kind, name, label)
    return match.group()

def readme_steps():
    lines = (ROOT / 'README.md').read_text(encoding='utf-8').splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith('## 1.'))
    out, nav = [], []
    i = start
    while i < len(lines):
        line = lines[i]
        if line.startswith('```'):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                buf.append(lines[i]); i += 1
            out.append(code('\n'.join(buf))); i += 1; continue
        if line.startswith('## '):
            title = line[3:]
            anchor = 'step-' + str(len(nav) + 1)
            nav.append((anchor, title))
            out.append('<h2 id="' + anchor + '">' + inline(title) + '</h2>'); i += 1; continue
        if line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip('|').split('|')]
                if not all(re.fullmatch(r'[: -]+', c) for c in cells): rows.append(cells)
                i += 1
            out.append(table(rows[1:], rows[0])); continue
        if line.startswith('- ') or re.match(r'^\d+\. ', line):
            ordered = bool(re.match(r'^\d+\. ', line))
            pattern, tag, items = (r'^\d+\. ' if ordered else r'^- '), ('ol' if ordered else 'ul'), []
            while i < len(lines) and re.match(pattern, lines[i]):
                items.append(re.sub(pattern, '', lines[i])); i += 1
            out.append('<' + tag + '>' + ''.join('<li>' + inline(t) + '</li>' for t in items) + '</' + tag + '>'); continue
        if line.strip(): out.append('<p>' + inline(line) + '</p>')
        i += 1
    return '\n'.join(out), nav

def build():
    sources = {p.name: p.read_text(encoding='utf-8') for p in sorted(ROOT.glob('*.tf'))}
    found = {}
    for filename, text in sources.items():
        for kind, label in re.findall(r'^resource "([^"]+)" "([^"]+)"', text, re.M):
            found[kind + '.' + label] = (filename, block(text, 'resource', kind, label))
    assert set(found) == set(LESSONS), 'Update LESSONS whenever Terraform resources change: ' + str(set(found) ^ set(LESSONS))
    cards = []
    for address, lesson in LESSONS.items():
        title, what, why, settings, connection, verify = lesson
        filename, hcl = found[address]
        group = 'network' if filename == 'network.tf' else ('identity' if filename == 'iam.tf' else 'cluster')
        cards.append('<section class="resource" data-resource="' + address + '" data-group="' + group + '" id="resource-' + address.replace('.', '-') + '"><p class="eyebrow">' + e(filename) + '</p><h3>' + e(title) + '</h3><p class="address"><code>' + e(address) + '</code></p><p><strong>What it does.</strong> ' + e(what) + '</p><p><strong>Why we need it.</strong> ' + e(why) + '</p>' + table(settings) + '<p><strong>How it connects.</strong> ' + e(connection) + '</p><div class="verify"><strong>Check it yourself</strong><p>' + e(verify) + '</p></div><details><summary>Read this exact resource in the project code</summary>' + code(hcl) + '</details></section>')
    steps, step_nav = readme_steps()
    nav = [('overview', 'Start here'), ('architecture', 'AWS connection diagram'), ('order', 'Creation order'), ('resources', 'Every resource explained'), ('lookups', 'Data sources and locals'), ('inputs', 'Inputs, outputs and syntax'), ('authentication', 'How local access works'), ('application', 'How the sample app works')] + step_nav + [('source', 'Complete source files'), ('sources', 'AWS reference notes')]
    diagram = '''<div class="architecture" role="img" aria-label="Local kubectl connects over HTTPS to the EKS public API from an allowed IP. The private API connects to one worker in a VPC with two public subnets."><div class="laptop">LOCAL COMPUTER<br><strong>AWS profile + kubectl</strong></div><div class="wire">HTTPS :443 + short-lived AWS token<br>&darr; public endpoint allows only your IPv4 /32</div><div class="control"><strong>AWS-managed EKS control plane</strong><br>Kubernetes API, scheduling and cluster state<br><small>Managed service; not a worker EC2 instance in your account</small></div><div class="vpc"><strong>YOUR AWS VPC &middot; 10.60.0.0/16</strong><div class="wire">Private API endpoint &harr; worker &middot; EKS cluster security group</div><div class="zones"><div><strong>Public subnet a</strong><br>10.60.1.0/24<br>Eligible availability zone A</div><div><strong>Public subnet b</strong><br>10.60.2.0/24<br>Different eligible availability zone B</div></div><div class="worker"><strong>ONE EC2 worker, in either subnet</strong><br>t3.small &middot; AL2023 &middot; 20 GiB root volume<br><span>VPC CNI + kube-proxy + CoreDNS + your application pod</span></div><div class="wire">Both subnet associations &rarr; one route table<br>0.0.0.0/0 &rarr; Internet Gateway &rarr; registries / AWS public endpoints</div></div></div>'''
    order = '''<div class="timeline"><div><b>Prepare network and roles</b><p>VPC, gateway, subnets, routes and route associations. In parallel, cluster/node IAM roles and policy attachments.</p></div><div><b>Create the EKS control plane</b><p>The cluster waits for the cluster-role policy attachment and the route associations.</p></div><div><b>Configure access and networking</b><p>The local access entry/policy and the two network addons can be created after the cluster. Compatible addon versions are looked up from the selected Kubernetes version.</p></div><div><b>Launch one managed worker</b><p>The node group waits for its role policies and the networking addon records; the worker then joins the private API.</p></div><div><b>Install CoreDNS</b><p>The DNS addon waits for the node group so its pods have a worker on which to run.</p></div><div><b>Connect and deploy your app</b><p>You run update-kubeconfig, verify one Ready node, apply app.yaml and open a localhost port-forward.</p></div></div><p>Terraform follows references and explicit <code>depends_on</code>, not the alphabetical order of .tf filenames. Independent branches may run together. Resource availability does not prove application health; use the checks in the runbook.</p>'''
    lookups = '''<h3>Data sources read; resources manage</h3>''' + table([
        ('data.aws_availability_zones.eks', 'Reads available standard AZs in us-east-1. Excludes physical zone ID use1-az3 because EKS does not support it. AZ letter names differ between accounts; choose by the returned eligible list.'),
        ('local.public_subnets', 'A local Terraform map, not an AWS resource. Keys a/b pair the first two eligible AZs with the two /24 CIDRs. Used by for_each.'),
        ('data.aws_caller_identity.current', 'Reads the deployment credentials\' account ID. Used to check that the chosen local admin IAM principal is in the same account. It does not automatically grant this identity cluster admin rights.'),
        ('data.aws_eks_addon_version.core', 'Three reads: vpc-cni, kube-proxy and coredns. Resolves compatible versions for the selected Kubernetes version. most_recent = true can select newer addon versions on later plans; inspect proposed upgrades.'),
        ('terraform / required_providers', 'Selects Terraform major version 1 and AWS provider major version 6. The dependency lock file fixes a specific provider release and hashes after init.'),
        ('provider "aws"', 'Uses us-east-1 and your selected AWS profile. default_tags labels supported resources; this block does not create an AWS account or grant permissions.')
    ], ('Block', 'What it is doing')) + '''<h3>Objects AWS manages behind the scenes</h3><p>These exist even though there is no separate resource block for each in this project:</p>''' + table([
        ('Cluster security group', 'EKS creates the group used for cluster/managed-worker communications. The project opens no inbound SSH or public application ports. API public CIDR restrictions are endpoint settings, not a new SSH rule.'),
        ('Cluster network interfaces', 'EKS creates managed interfaces in the selected VPC subnets for control-plane-to-VPC communication.'),
        ('Auto Scaling group and worker EC2', 'The managed node group drives an Auto Scaling group, launch configuration/template details and the EC2 worker lifecycle. The node IAM role is carried through an instance profile.'),
        ('Worker storage and public IPv4', 'The worker has its configured root EBS volume and a public IPv4 for outbound connectivity in this no-NAT design. These can incur separate charges.'),
        ('Worker access entry', 'With API authentication and managed node groups, EKS handles the node-role access needed to join. This differs from the STANDARD local-admin entry declared in iam.tf.'),
        ('Kubernetes system objects', 'The managed addons create their Kubernetes Deployments/DaemonSets, pods and related objects. A pod is not a separate EC2 instance.')
    ], ('Managed object', 'Owner and purpose')) + '''<p>Inspect these in the Console, but manage them through their owning EKS/Terraform resources. Manually deleting managed interfaces, node instances or security groups can break the lab.</p>'''
    inputs = table([
        ('cluster_name', 'Default classroom-eks; used in EKS naming, IAM prefixes, tags and the connection alias.'),
        ('kubernetes_version', 'Default 1.37 in this project. Verify current us-east-1 standard-support availability before apply; match kubectl within one minor version.'),
        ('local_public_ip_cidr', 'Required: your current network public IPv4/32. Used only as the public API allowlist. VPN/network changes may require a reviewed Terraform update.'),
        ('admin_principal_arn', 'Required: the EXISTING IAM user or role behind your laptop AWS profile. IAM ARN, not root or an STS assumed-role session ARN. This lab grants it full cluster administration.'),
        ('node_instance_type', 'Defaults to t3.small. Controls worker size; it does not determine the control-plane size or remove the EKS fee.')
    ], ('Input variable', 'Meaning')) + '''<h3>Outputs are labels/results, not new resources</h3>''' + table([
        ('cluster_name / region / node_group_name', 'Identify which cluster and node group to inspect and connect to.'),
        ('cluster_endpoint', 'The API URL, not the Nginx website URL and not a standalone login credential.'),
        ('vpc_id / subnet_ids / availability_zones', 'Show where the cluster network was created. Useful for verifying Console settings.'),
        ('authorized_admin', 'Shows the exact IAM principal Terraform registered for local access.'),
        ('connect_command', 'Prints the AWS CLI command to create/merge your local kubeconfig. You must run it; printing an output does not execute it.')
    ], ('Output', 'How to use it')) + '''<h3>Read Terraform expressions confidently</h3>''' + table([
        ('aws_vpc.lab.id', 'Read the ID created by the aws_vpc resource named lab. This reference establishes a dependency.'),
        ('var.cluster_name', 'Read an input variable. local.public_subnets reads a local calculated value instead.'),
        ('for_each / each.key / each.value', 'Repeat a block for stable map/set keys and access each item. Two subnets do not mean two worker nodes.'),
        ('[for subnet in aws_subnet.public : subnet.id]', 'Collect the IDs of both subnet resources into a list.'),
        ('toset([...])', 'Create a set of unique strings used as stable for_each keys.'),
        ('depends_on', 'Explicit ordering for a dependency not fully expressed by a direct value reference, such as role policy readiness.'),
        ('name_prefix / tags', 'Readable naming helpers. Resource references and AWS IDs, rather than display tags, identify dependencies.'),
        ('lifecycle.precondition', 'Reject an invalid configuration before managing that resource. It does not create IAM permissions.')
    ], ('Syntax', 'Simple reading'))
    auth = '''<div class="flow"><div>Local AWS profile<br><strong>Who am I?</strong></div><span>&rarr;</span><div>AWS CLI token<br><strong>Temporary authentication</strong></div><span>&rarr;</span><div>EKS access entry<br><strong>Recognize identity</strong></div><span>&rarr;</span><div>Access policy<br><strong>Allow Kubernetes actions</strong></div></div><p>Separately, your laptop must pass the public IPv4/32 network allowlist. <strong>All three gates matter:</strong> network reachability, valid IAM authentication, and Kubernetes authorization.</p><ul><li>The cluster IAM role belongs to the EKS service.</li><li>The node IAM role belongs to the EC2 worker and its lab networking components.</li><li>The admin principal is your existing IAM user/role for local kubectl access.</li></ul><p><code>aws eks update-kubeconfig</code> stores the endpoint, cluster certificate information and AWS token command in your home kubeconfig and selects the context. It does not create an SSH connection or download a permanent API password. kubectl invokes the AWS CLI to obtain short-lived credentials; refresh SSO when needed.</p><p>For SSO, obtain the full underlying IAM role ARN, including its path, from IAM or your administrator. The STS assumed-role session ARN returned by STS is useful for diagnosing identity but must not be pasted into admin_principal_arn.</p>'''
    application = table([
        ('Namespace demo', 'Groups the sample Kubernetes objects under a separate name. A namespace alone is not a network isolation policy.'),
        ('Deployment hello', 'Requests one replica of the Nginx pod. Kubernetes tries to maintain it on the available worker.'),
        ('Container image', 'Uses the official Nginx stable tag mirrored in ECR Public. A moving tag can change; pin a verified digest for controlled deployments.'),
        ('Labels and selectors', 'The pod has app: hello. The Deployment and Service select that same label so traffic reaches the intended pod.'),
        ('Resource requests and limits', 'Requests reserve scheduling capacity; limits cap container usage. CPU is in millicores; Mi is mebibytes of memory. These settings help the tiny demo fit on the worker.'),
        ('ClusterIP Service hello', 'Creates an internal Kubernetes virtual address on port 80 forwarding to the selected pod port 80. It creates no AWS load balancer.'),
        ('kubectl port-forward', 'Opens a temporary local listener at localhost:8080 through the Kubernetes API to the application. Keep the command running and stop it with Ctrl+C.')
    ], ('app.yaml component', 'What it does')) + '''<div class="flow"><div>Browser<br>localhost:8080</div><span>&rarr;</span><div>kubectl port-forward<br>API tunnel</div><span>&rarr;</span><div>Selected hello pod<br>Nginx :80</div></div><p>These three YAML objects are created by <code>kubectl apply -f app.yaml</code>, not by Terraform. No AWS LoadBalancer service, Ingress, EBS CSI driver or application persistent volume is configured. Delete any extra cloud-backed Kubernetes objects you add before destroying the cluster.</p>'''
    overview = '''<p class="eyebrow">Terraform explained through one real project</p><h1>Understand every part<br>of your EKS cluster.</h1><p class="lead">One worker in North Virginia. A network you can explain. A local connection you can verify. Read the diagrams, inspect each resource, then follow the runbook.</p><div class="facts"><div><b>us-east-1</b><span>North Virginia</span></div><div><b>1 worker</b><span>Normal operating count</span></div><div><b>2 subnets</b><span>Different eligible zones</span></div><div><b>20 objects</b><span>Explicit resource instances</span></div></div><aside class="cost"><strong>Cost: EKS is not guaranteed free-tier.</strong><p>The standard-support control plane costs $0.10/hour (about $73 for 730 hours), plus EC2, EBS, public IPv4 and other usage. Eligible credits may offset charges. No NAT Gateway or load balancer is created by this project. Destroy after the demo.</p></aside><h3>A simple mental picture</h3><p><strong>Control plane = coordinator.</strong> AWS operates the Kubernetes API and coordination services. <strong>Worker node = computer.</strong> Your one EC2 worker runs system pods and your application. <strong>Pod = running application unit.</strong> Multiple pods share that one worker. Terraform declares the AWS infrastructure; kubectl declares the sample Kubernetes application.</p><p>This guide matches the files in this folder. It explains <strong>15 Terraform resource blocks expanding to 20 explicitly managed resource instances</strong>, plus three data-source blocks, local values, inputs, outputs and service-managed infrastructure. The 20 count excludes AWS-created underlying objects and Kubernetes application objects; adding or changing the project can change the count.</p>'''
    overview += '<p>For a separate topology and design document, open the <a href="architecture.html">EKS architecture plan</a>: interactive blueprint, traffic paths, IAM boundaries, design decisions and operational acceptance checks.</p>'
    source = '<h2 id="source">Complete source files</h2><p>These are copied directly from the project when the guide is built. Keep file names and the relative working directory intact. Read the resource explanations above before running commands.</p>'
    for filename, text in sources.items():
        source += '<details><summary>' + e(filename) + '</summary>' + code(text) + '</details>'
    source += '<details><summary>terraform.tfvars.example</summary>' + code((ROOT / 'terraform.tfvars.example').read_text()) + '</details><details><summary>app.yaml</summary>' + code((ROOT / 'app.yaml').read_text()) + '</details>'
    references = '''<h2 id="sources">AWS reference notes and verification</h2><p>Documentation checked 21 November 2026. Terraform validation and mock tests validate configuration, not a running AWS deployment. No AWS resources were created while writing this guide. See <a href="VALIDATION.md">the actual verification report</a>.</p><ul><li><a href="https://aws.amazon.com/eks/pricing/">EKS pricing</a> supports the control-plane fee; EC2, storage and networking are billed separately.</li><li><a href="https://docs.aws.amazon.com/eks/latest/userguide/network-reqs.html">EKS network requirements</a> explain the two-AZ subnet requirement and unsupported zone IDs.</li><li><a href="https://docs.aws.amazon.com/eks/latest/userguide/sec-group-reqs.html">EKS security groups</a> describe cluster and worker communication.</li><li><a href="https://docs.aws.amazon.com/eks/latest/userguide/eks-networking-add-ons.html">Networking addons</a> describe CNI, kube-proxy and CoreDNS.</li><li><a href="https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html">Node IAM permissions</a> explain worker and registry policies.</li><li><a href="https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html">Access entries</a> and <a href="https://docs.aws.amazon.com/eks/latest/userguide/create-kubeconfig.html">local kubeconfig</a> explain IAM-backed local access.</li><li><a href="https://docs.aws.amazon.com/eks/latest/userguide/managed-node-update-behavior.html">Managed node updates</a> explain temporary capacity changes and draining.</li></ul>'''
    css = '''*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:24px}body{margin:0;background:#edf3f8;color:#19344c;font:17px/1.75 system-ui,sans-serif}aside.nav{position:fixed;inset:0 auto 0 0;width:260px;overflow-y:auto;background:#102e46;color:white;padding:28px 20px}.brand{font-size:22px;font-weight:800}.nav p{color:#bdcfdd;font-size:14px}.nav a{display:block;padding:8px;border-radius:5px;font-size:14px;color:#e0edf7;text-decoration:none;line-height:1.45}.nav a:hover{background:#26465f}main{margin-left:260px;max-width:1480px;padding:48px 44px}header{padding-bottom:28px}.eyebrow{color:#267c82;letter-spacing:1.7px;font-size:13px;font-weight:800;text-transform:uppercase}h1{font-size:clamp(36px,5vw,62px);line-height:1.1;margin:18px 0 24px}h2{font-size:29px;line-height:1.3;border-top:2px solid #bdd3e2;padding-top:28px;margin:46px 0 24px}h3{font-size:23px;line-height:1.35;margin:16px 0}.lead{font-size:21px;max-width:75ch;color:#4c677c}p,li{max-width:95ch}a{color:#176a8a}li{margin:10px 0}article{background:white;border:1px solid #cfdfeb;border-radius:14px;padding:28px 36px}.facts{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:28px 0}.facts div{padding:18px;background:white;border:1px solid #cbdeeb;border-radius:9px}.facts b,.facts span{display:block}.facts b{font-size:23px}.facts span{font-size:14px;color:#526d82}.cost{background:#fff0d9;border-left:5px solid #c78624;padding:18px 24px;border-radius:5px}.cost p{margin:8px 0}pre{background:#112f46;color:#e7f3fd;padding:22px;border-radius:8px;overflow:auto;font-size:14px;line-height:1.7;position:relative}code{font-family:Consolas,monospace}p code,li code,td code{font-size:.9em;background:#eaf2f8;padding:2px 5px;border-radius:4px;overflow-wrap:anywhere}.table{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15px;line-height:1.65}th,td{border:1px solid #d2e0eb;padding:13px;text-align:left;vertical-align:top}th{background:#eaf2f8}td:first-child{width:32%;font-weight:650;overflow-wrap:anywhere}.resource{margin:26px 0;padding:26px;border:1px solid #bdd7df;border-left:5px solid #2b8589;border-radius:9px;background:#fbfdff}.resource[hidden]{display:none}.address{font-size:15px;color:#3d607b}.verify{padding:16px 20px;margin:20px 0;background:#e6f5ee;border-radius:7px}.verify p{margin:8px 0 0}.architecture{text-align:center;border:1px solid #c2d7e8;border-radius:12px;padding:26px;background:#f3f8fc}.laptop{display:inline-block;background:#d9f0ea;border:1px solid #83b9ad;padding:18px 28px;border-radius:8px}.wire{padding:17px;font-size:15px}.control{background:#e1e3fa;border:1px solid #a0a7d7;padding:22px;border-radius:8px}.vpc{border:2px dashed #5a94b1;padding:22px;margin-top:20px;border-radius:10px}.zones{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:18px 0}.zones>div{background:#e0edf8;border:1px solid #8db2ce;padding:20px;border-radius:8px}.worker{background:#fff0d9;border:1px solid #d7ac6b;padding:20px;border-radius:8px}.worker span{font-size:15px}.timeline{border-left:3px solid #3e969c;padding-left:26px}.timeline div{padding:10px 0 14px}.timeline p{margin:8px 0}.flow{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:24px 0}.flow div{flex:1;min-width:130px;text-align:center;background:#e8f1f8;padding:18px;border:1px solid #c1d6e6;border-radius:8px;font-size:15px}.flow span{color:#337b83}details{padding:14px;border:1px solid #cddde8;border-radius:7px;margin:16px 0}summary{font-weight:700;cursor:pointer}.toolbar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:20px 0}.toolbar input{min-width:240px;flex:1;padding:12px;border:1px solid #a5bfce;border-radius:6px;font:inherit}.toolbar button,.actions button{background:#fff;border:1px solid #9ebacb;border-radius:6px;padding:10px 14px;font:inherit;font-size:14px;cursor:pointer}.toolbar button:hover,.actions button:hover{background:#dceef0}.actions{display:flex;gap:16px;align-items:center;margin:24px 0}.count{font-size:14px;color:#4d6a7e}footer{padding:30px 0;color:#4f6c81;font-size:14px}:focus-visible{outline:3px solid #ca8b24;outline-offset:3px}@media(max-width:1050px){aside.nav{position:relative;width:auto;max-height:300px}main{margin:0;padding:28px 24px}}@media(max-width:680px){main{padding:22px 12px}article{padding:22px 16px}.resource{padding:20px 15px}.facts{grid-template-columns:1fr 1fr}.zones{grid-template-columns:1fr}.architecture,.vpc{padding:15px}h2{font-size:25px}pre{padding:16px}.flow{display:block}.flow div{margin:8px 0}.flow span{display:block;text-align:center;transform:rotate(90deg)}}@media print{aside.nav,.toolbar,.actions{display:none}main{margin:0;padding:0;max-width:none}body{background:white;font-size:11pt}article{border:0;padding:0}.resource{border:1px solid #bbb;padding:16px}.resource[hidden]{display:block}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eee;color:black}h2,h3,summary{break-after:avoid}.facts{grid-template-columns:repeat(4,1fr)}}'''
    js = '''const cards=[...document.querySelectorAll('[data-resource]')];const search=document.querySelector('#resource-search');search.addEventListener('input',()=>{const q=search.value.toLowerCase().trim();let n=0;cards.forEach(c=>{const show=c.textContent.toLowerCase().includes(q);c.hidden=!show;if(show)n++});document.querySelector('#resource-count').textContent=n+' of '+cards.length+' resource blocks shown'});document.querySelector('#show-all').onclick=()=>{search.value='';search.dispatchEvent(new Event('input'))};document.querySelector('#print-guide').onclick=()=>{const closed=[...document.querySelectorAll('details:not([open])')];closed.forEach(d=>d.open=true);window.print();closed.forEach(d=>d.open=false)};'''
    page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Every resource in a simple Terraform EKS project explained with AWS diagrams, code, checks and local kubectl steps."><title>EKS Classroom | Every resource explained</title><style>' + css + '</style></head><body><aside class="nav" aria-label="Guide navigation"><div class="brand">EKS Classroom</div><p>Understand. Build. Connect.</p><nav>' + ''.join('<a href="#' + a + '">' + e(t) + '</a>' for a, t in nav) + '<a href="../../index.html">Full Terraform course</a></nav></aside><main><header id="overview">' + overview + '<div class="actions"><a href="#resources">Explore the resources</a><a href="#step-1">Open the runbook</a><button id="print-guide" type="button">Print / save PDF</button></div></header><article><h2 id="architecture">How the AWS pieces connect</h2>' + diagram + '<p>The public worker needs a public IPv4, a subnet route to the Internet Gateway and permitted outbound traffic. Calling a subnet public does not by itself allow inbound application access. The laptop uses the public API; the worker uses the private API.</p><h2 id="order">What is created first?</h2>' + order + '<h2 id="resources">Every Terraform resource, explained</h2><p>Read the purpose, important settings and verification steps without opening the code. Expand the code when you are ready to connect the explanation to the exact implementation.</p><div class="toolbar"><label for="resource-search">Find a resource</label><input id="resource-search" type="search" placeholder="Try subnet, IAM, CNI or local access"><button id="show-all" type="button">Show all</button></div><p id="resource-count" class="count" aria-live="polite">15 of 15 resource blocks shown</p>' + ''.join(cards) + '<h2 id="lookups">Data sources, local values and AWS-managed objects</h2>' + lookups + '<h2 id="inputs">Inputs, outputs and Terraform syntax</h2>' + inputs + '<h2 id="authentication">How your local computer gets access</h2>' + auth + '<h2 id="application">What app.yaml does</h2>' + application + steps + source + references + '</article><footer>Offline HTML guide. Rebuild after code changes with <code>python tools/build_guide.py</code> from this project folder. Original AWS deployment files remain the source of truth.</footer><script>' + js + '</script></main></body></html>'
    (ROOT / 'guide.html').write_bytes(page.encode('utf-8'))
    print('Built guide.html: all 15 resource blocks covered, 20 explicit resource instances explained.')

if __name__ == '__main__':
    build()
