# What Makes a Subnet Public?

Practice for *Checkpoint 1*. Nothing in a subnet's own properties says "public". A subnet is public when its route table
sends `0.0.0.0/0` to an internet gateway. `network.yaml` has a VPC and two subnets. Make `WebSubnet` public and leave
`DataSubnet` alone.

| Piece | Rule |
| --- | --- |
| an internet gateway | attached to the VPC with `AWS::EC2::VPCGatewayAttachment` |
| one route table | in the VPC, with one route: `0.0.0.0/0` → the internet gateway |
| the route waits for the attachment | `DependsOn` on the `AWS::EC2::Route` |
| the association | `WebSubnet` with that route table. `DataSubnet` gets none, so it stays private |
| `WebSubnet` | `MapPublicIpOnLaunch: true` |
| `WebSecurityGroup` | only tcp 443 from `0.0.0.0/0` (the starter opens every port) |

You choose the logical ids of the new resources.

Why the `DependsOn`? CloudFormation orders resources by their references. The route names the gateway and the table, not
the attachment. Without the hint it may be created first, and AWS refuses a route to a gateway that is not attached.

Save a file to run the checks. Passing gives practice XP; it does not change the checkpoint.
