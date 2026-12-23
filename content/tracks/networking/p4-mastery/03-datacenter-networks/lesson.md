# Data Centre, Cloud and Kubernetes Networks

"The cloud has no routers", people say, because they cannot see them. This lesson takes the ideas of the track
(prefixes, tunnels, NAT, filters) and finds them again under the names used by data centres, clouds and Kubernetes.

## Leaf and spine

Old networks were trees: servers, access, distribution, core. Modern applications talk mostly **between servers** (*east-west*), so the
data centre became flat and wide:

```text
      spine 1    spine 2    spine 3    spine 4
         |  each leaf connects to every spine  |
      leaf A     leaf B     leaf C     leaf D        one per rack
      servers    servers    servers    servers
```

Any two servers in different racks are the same distance apart (leaf, spine, leaf): predictable latency. To grow, add leaves for ports, or
spines for capacity. A spine that fails takes away a quarter of the capacity, and nothing else. The links are routed (often with BGP), so there are no layer 2 loops.

**ECMP** (equal-cost multipath) uses all the paths. The switch computes a **hash of the 5-tuple** (protocol, addresses, ports) and picks the path with it. So:

- all the packets of a flow take the same path and stay in order;
- **one flow never goes faster than one link**, and two big flows may collide on the same one while others are idle. Use several connections for large copies;
- if one of the paths is broken, *some* connections fail and others work, always the same ones. When "a quarter of the requests fail", think of a hash.

## Underlay and overlay

Thousands of customers want their own `10.0.0.0/16`, with virtual machines that move. The physical network (**underlay**) only knows how to reach servers. On top of it, each
server wraps the packets of its guests: that is the **overlay**. With **VXLAN**:

```text
[ Ethernet | IP server 1 -> server 9 | UDP 4789 | VXLAN, network 5001 | [ Ethernet | IP 10.0.0.4 -> 10.0.0.7 | ... ] ]
```

The 24-bit network number allows 16 million separate networks (a VLAN has 4094). The cost is 50 bytes per packet and some CPU: raise the MTU below, or lower it inside.

## A VPC, translated

| Cloud | What it really is |
| --- | --- |
| VPC or VNet | an overlay network; a mapping service knows which server has each address |
| subnet | a prefix, and in AWS one zone |
| route table | the routing table of an invisible router |
| internet gateway | 1:1 NAT between private and public address |
| NAT gateway | source NAT with ports |
| security group | stateful filter at each interface |
| network ACL | stateless filter at the subnet |

There is no real layer 2: broadcast does not work, and the provider answers ARP itself. That is why tricks such as moving an address with gratuitous ARP fail in a cloud.

### Connecting networks

| Option | Use it when |
| --- | --- |
| peering | a few VPCs; it is **not transitive**: A–B and B–C does not give A–C |
| transit gateway or virtual WAN | many VPCs and offices: a central router |
| private endpoint (PrivateLink) | you want one *service*, not a network; overlapping addresses do not matter |
| VPN, dedicated line | your own data centre; both speak BGP |

## Kubernetes

The model has one rule: **every pod has its own address, and any pod can reach any other without NAT**. How it is done is the job of the **CNI** plugin:

- *overlay*: pods have invented addresses, and nodes wrap the traffic (Flannel, Cilium and Calico in VXLAN mode);
- *native*: pods get real VPC addresses (the AWS VPC CNI), with no wrapping, but they **use up the subnet**;
- *routed*: nodes announce their pods' prefixes with BGP (Calico).

A **Service** is a virtual address that exists on no interface. Each node has rules (iptables, nftables, IPVS or eBPF) that rewrite the destination to a healthy pod: destination NAT, per
*connection*, which brings back the problem of gRPC and layer 4. Traffic that leaves the cluster is normally translated to the node's address, and then perhaps
again at the NAT gateway.

By default everything can talk to everything. A **NetworkPolicy** is a stateful allow-list by labels, and it only works if the CNI implements it. Start with a default deny per namespace, and remember to allow DNS.

**eBPF** runs small verified programs inside the kernel. Cilium uses it to replace long iptables lists with hash tables and to see each flow with the names of its pods. A **service mesh** adds mTLS, retries and metrics
per request, with a proxy for each pod or each node.

## Latency and money

| Between | Round trip, roughly |
| --- | --- |
| same rack | under 0.1 ms |
| zones of one region | 0.5 to 2 ms |
| regions of one continent | 10 to 70 ms |
| São Paulo and Virginia | about 115 ms |

Two milliseconds sound like nothing, until a page makes 200 queries in series to a database in another zone. And clouds charge for traffic **between zones**, through NAT gateways and
towards the internet: a chatty architecture shows up on the invoice. Keep calls in the zone when you can, use private endpoints for storage, and one NAT per zone.

## Summary

- Leaf-spine gives equal distances; ECMP spreads flows, not packets.
- Overlays wrap virtual networks over the physical one and cost MTU.
- A VPC is routing, NAT and filters with other names; peering is not transitive.
- Pods have their own addresses; Services are destination NAT; policies need a CNI that applies them.
- Zones cost latency and money.

## Further reading

- RFC 7938, "Use of BGP for Routing in Large-Scale Data Centers": <https://www.rfc-editor.org/rfc/rfc7938>
- RFC 7348, "Virtual eXtensible Local Area Network (VXLAN)": <https://www.rfc-editor.org/rfc/rfc7348>
- Kubernetes, "Cluster Networking" and "Network Policies": <https://kubernetes.io/docs/concepts/cluster-administration/networking/>
- AWS, "How Amazon VPC works": <https://docs.aws.amazon.com/vpc/latest/userguide/how-it-works.html>
- Cilium documentation, "eBPF Datapath": <https://docs.cilium.io/en/stable/network/ebpf/>
