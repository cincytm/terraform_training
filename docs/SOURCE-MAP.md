# Original class material → cleaned labs

The original files are preserved in the parent directory and are intentionally not copied into Git because some contain credential-shaped values. Only rewritten examples are tracked.

| Original | Cleaned lesson |
| --- | --- |
| Demo1.txt | [Your first EC2 instance](../demos/01-first-ec2/README.md) |
| Demo2.txt + basic notes | [Change, replace, and destroy](../demos/02-change-ami/README.md) |
| Demo3.txt | [Create a private GitHub repository](../demos/03-github-provider/README.md) |
| Demo4.txt | [Install Nginx over SSH](../demos/04-remote-exec/README.md) |
| demo5.txt | [Run a command on your own computer](../demos/05-local-exec/README.md) |
| demo6.txt | [Creation and destruction provisioners](../demos/06-provisioner-lifecycle/README.md) |
| demo7.txt | [Understand provisioner failures](../demos/07-failure-behavior/README.md) |
| Demo8_file.txt | [Upload and run a shell script](../demos/08-file-upload/README.md) |
| Demo9.txt + new 2.txt | [Create three instances with count](../demos/09-count/README.md) |
| Terrafrom_Project_Demo.txt + Basic_Concepts.pptx | [Build the complete AWS network](../demos/10-vpc-project/README.md) |
| Added requested demo | [Generate, attach, save, and output a PEM key](../demos/11-generated-pem/README.md) |
| Added requested IAM demo | [Give EC2 an IAM role](../demos/12-iam-role/README.md) |
| Advance concepts .txt + Terraform_Understand_Basic_function.txt + new 1.txt | [Variables, outputs, state, and drift](../demos/13-variables-state/README.md) |

Basic_Concepts.pptx: provider, state, desired/current state, versions, refresh, state commands and VPC architecture are covered in the guide and demos 10/13.
Terrafrom_Explained.txt: setup, EC2, AMI changes, variables, outputs and destroy are covered throughout.
Advance concepts .txt: variable assignment, count, logging, formatting, validation, replacement, saved plans, comments and provisioners are covered in demos and the advanced section.
The malformed cross-resource example is rewritten as real network references in the classroom module; these are same-account references, not cross-account access.
Unrelated personal HTML, chat, animal and test files, the audio recording and Helm/Kubernetes material in test1.txt are outside this Terraform curriculum. Audio was inventoried but not transcribed.
