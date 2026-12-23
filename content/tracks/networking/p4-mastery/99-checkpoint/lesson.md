# Final Exam: Networking

This is the last checkpoint of the track. It has two parts, and you need both:

1. **The quiz** (press **Q**): eight questions over the advanced phases. You need 7 right.
2. **The integration project** (press **Enter**): a tool that reviews a network change before it
   goes in: is it sound, what does it break, what does it move, and what stops surviving a
   failure?

Do them in any order. Before you start, review:

| Lesson | Ask yourself |
| --- | --- |
| Dynamic routing | Why does BGP often prefer a longer path? What makes a route leak possible, and what limits it? |
| Data centre networks | What does ECMP hash, and why does one flow never use two paths? What does an overlay cost? |
| Troubleshooting | Which capture would prove that the network is not the problem? |
| Operations | What must a change have before it starts? What do flow logs show that a counter does not? |
| The secure edge | How long does each device on the path remember an idle connection? |

> [!TIP]
> Draw the network of `tests/campus.py` on paper before writing `trace`. It is what you would do
> in a real change review.
