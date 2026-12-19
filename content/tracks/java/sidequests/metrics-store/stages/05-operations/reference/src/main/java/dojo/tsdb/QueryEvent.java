package dojo.tsdb;

import jdk.jfr.Category;
import jdk.jfr.Description;
import jdk.jfr.Event;
import jdk.jfr.Label;
import jdk.jfr.Name;

/** One query, recorded by Java Flight Recorder when a recording enables it. */
@Name("dojo.tsdb.Query")
@Label("Time-series query")
@Category({"Dojo", "TSDB"})
@Description("A range or downsample query and how much it decoded")
final class QueryEvent extends Event {
    @Label("Series")
    String series;

    @Label("Kind")
    String kind;

    @Label("From")
    long from;

    @Label("To")
    long to;

    @Label("Chunks scanned")
    int chunksScanned;

    @Label("Points scanned")
    int pointsScanned;

    @Label("Returned")
    int returned;
}
