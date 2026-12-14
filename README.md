<<<<<<< HEAD
# Terraform Classroom

Open **index.html** in your browser. It works offline, with diagrams, complete code, setup instructions, copy buttons and printable lessons.

Start with AWS account safety, tool installation, profile authentication and SSH key generation. Then run one demo at a time. Each demo README has its workflow and cleanup.

- `demos/`: 13 independent roots, with numbered lessons and example inputs.
- `modules/classroom/`: readable VPC, subnet, routes, security group, public key and EC2 implementation.
- `docs/SOURCE-MAP.md`: original notes mapped to the rewritten labs.
- `docs/VALIDATION.md`: actual verification and limits.
- `projects/eks-single-node/`: simple North Virginia EKS project, one worker, VPC/subnets and local kubectl connection guide. EKS incurs charges; it is not guaranteed free-tier.
- `projects/ec2-vpc-simple/`: corrected standalone EC2/VPC/ENI/Elastic IP web-server project from the class notes, with local SSH steps.

This is the clean local Git repository. Original class files remain unchanged outside it. Do not add the parent folder to Git: the old notes contain credential-shaped examples. New examples use AWS profiles, never embedded credentials.

Cloud resources incur charges. Run the destroy workflow in each demo before deleting folders. Private PEM keys and Terraform state are sensitive; the generated-key lesson stores the key in state even though its output is marked sensitive.

No AWS changes, account creation, remote Git repository creation or publication are performed by creating these files.
=======
# terraform_training
terraform_training
>>>>>>> origin/main
