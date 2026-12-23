# Congestion Window

The last lesson explained how TCP turns a lossy network into a reliable stream, and why a new
connection starts slowly. In this kata you write the sender's side of that: the timer that
decides when a segment is lost, and the window that decides how much may be in flight. The
last two functions answer questions you will be asked at work, such as why a 300 KB response
takes five round trips on a gigabit link. Press **Enter** to create the kata folder and open it.
