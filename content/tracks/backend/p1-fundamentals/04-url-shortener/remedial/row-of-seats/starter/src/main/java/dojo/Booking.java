package dojo;

import java.sql.Connection;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Seats of a cinema in a database. */
public class Booking {
    public Booking(Connection connection) {
        // todo
    }

    public boolean book(int show, String customer, List<String> seats) throws SQLException {
        throw new UnsupportedOperationException("todo book");
    }

    public Set<String> taken(int show) throws SQLException {
        throw new UnsupportedOperationException("todo taken");
    }

    public int cancel(int show, String customer) throws SQLException {
        throw new UnsupportedOperationException("todo cancel");
    }

    public Map<Integer, Integer> soldByShow() throws SQLException {
        throw new UnsupportedOperationException("todo soldByShow");
    }
}
