# Ethernet, Switches and VLANs

Before a packet can cross the world it has to reach the box in the corner. This lesson is about
that first hop: one local network, its frames, and the device that joins its cables.

## Frames and MAC addresses

An Ethernet **frame** is what really travels on the cable:

```text
| destination MAC | source MAC | type  | payload        | FCS |
| 6 bytes         | 6 bytes    | 2     | 46-1500 bytes  | 4   |
```

- A **MAC address** has 48 bits, given to the network card: `3c:22:fb:12:9a:01`. The first 24 bits
  identify the manufacturer. Phones and laptops now use random ones on Wi-Fi for privacy.
- `ff:ff:ff:ff:ff:ff` is the **broadcast** address: every device of the network must read it.
- The **type** says what is inside: `0x0800` IPv4, `0x86dd` IPv6, `0x0806` ARP.
- The **FCS** is a checksum. A damaged frame is dropped in silence; nobody resends it at this layer.

## How a switch learns

A switch is not configured with who is where. It watches the **source** address of each frame and
fills its table, then uses the table for the **destination**:

1. A frame from `aa` arrives on port 1: remember `aa → port 1`.
2. Is the destination in the table? Send the frame to that port only.
3. Unknown, or broadcast? **Flood**: send it to every port except the one it came from.

The answer to a flooded frame teaches the switch the missing address, so flooding stops by itself.
Entries expire after some minutes (300 seconds is a common default), so a laptop that moves to
another desk is found again.

## ARP: from IP to MAC

A program gives the system an IP address, but the frame needs a MAC. On IPv4 the host asks everyone:

```text
who has 10.0.10.1? tell 10.0.10.20        (broadcast)
10.0.10.1 is at 52:54:00:aa:bb:01         (only to the one who asked)
```

The answer is cached (`ip neigh` shows it). The key decision is *whose* MAC to ask for:

- destination **in my subnet**: the MAC of the destination;
- destination **anywhere else**: the MAC of my **gateway**. The packet keeps the final IP address,
  but the frame goes to the router.

ARP believes any answer, which allows *ARP spoofing* on a hostile LAN: encrypt what matters, and on
managed switches enable dynamic ARP inspection.

## VLANs: many networks in one switch

All the ports a broadcast can reach are a **broadcast domain**. As it grows, so do the noise and the
damage that one bad device can do. A **VLAN** splits a switch into several separate ones:

- an **access port** belongs to one VLAN; the PC connected to it knows nothing about VLANs;
- a **trunk** carries many VLANs between switches (or to a router or hypervisor), and each frame gets a 4-byte
  **802.1Q tag** with the VLAN number, from 1 to 4094;
- frames never cross from one VLAN to another. For that you need a **router** (or a *layer 3 switch*,
  which is a switch with a router inside), and that is exactly where you put the filters.

The usual plan is one VLAN per kind of device (staff, phones, cameras, guests), with **one IP subnet
per VLAN**.

## Loops and spanning tree

Two cables between two switches look like a good backup. But Ethernet frames have no TTL: a broadcast
goes around the loop forever, multiplied at each turn, and the network is dead in seconds (a *broadcast
storm*). There are two answers:

- **Spanning tree** (STP, today RSTP): the switches talk and block the extra links, opening one only
  if another fails.
- **Link aggregation** (LACP): several cables act as one logical link, so there is no loop and you use
  all the bandwidth.

## MTU

The **MTU** is the largest payload of a frame: 1500 bytes on normal Ethernet, about 9000 with **jumbo
frames**, common in storage and data centre networks. Every device of one link must agree. When they do
not, small packets pass and large ones disappear, one of the most confusing failures there is. You will
hunt it in phase 4.

## A few words about Wi-Fi

Wi-Fi also carries frames with MAC addresses, but the air is **shared**: one station talks at a time on
each channel, and every frame is acknowledged because so many are lost. So the speed on the box is divided
among everybody, latency varies, and "it works with the cable" is a real diagnosis.

## Summary

- A switch learns from source addresses, forwards to known destinations and floods the rest.
- ARP finds the MAC of the destination if it is local, or of the gateway if it is not.
- A VLAN is a separate broadcast domain; trunks carry several with tags; a router joins them.
- A layer 2 loop kills the network: spanning tree or link aggregation prevents it.
- All devices on a link need the same MTU.

## Further reading

- Peterson and Davie, *Computer Networks: A Systems Approach*, "Switched Ethernet": <https://book.systemsapproach.org/internetworking/ethernet.html>
- RFC 826, "An Ethernet Address Resolution Protocol": <https://www.rfc-editor.org/rfc/rfc826>
- Linux `bridge(8)`: <https://man7.org/linux/man-pages/man8/bridge.8.html> and `ip-neighbour(8)`: <https://man7.org/linux/man-pages/man8/ip-neighbour.8.html>
- Practical Networking, "Virtual Local Area Networks (VLANs)": <https://www.practicalnetworking.net/stand-alone/vlans/>
