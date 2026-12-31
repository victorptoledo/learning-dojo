package dojo;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/** Seats of a cinema in a database. */
public class Booking {
    private static final String TAKEN = "23505";

    private final Connection connection;

    public Booking(Connection connection) {
        this.connection = connection;
    }

    public boolean book(int show, String customer, List<String> seats) throws SQLException {
        if (seats.isEmpty()) {
            throw new IllegalArgumentException("no seats");
        }
        boolean before = connection.getAutoCommit();
        connection.setAutoCommit(false);
        try {
            insert(show, customer, seats);
            connection.commit();
            return true;
        } catch (SQLException e) {
            connection.rollback();
            if (TAKEN.equals(e.getSQLState())) {
                return false;
            }
            throw e;
        } finally {
            connection.setAutoCommit(before);
        }
    }

    private void insert(int show, String customer, List<String> seats) throws SQLException {
        try (PreparedStatement insert = connection.prepareStatement("INSERT INTO bookings (show_id, seat, customer) VALUES (?, ?, ?)")) {
            for (String seat : seats) {
                insert.setInt(1, show);
                insert.setString(2, seat);
                insert.setString(3, customer);
                insert.executeUpdate();
            }
        }
    }

    public Set<String> taken(int show) throws SQLException {
        try (PreparedStatement query = connection.prepareStatement("SELECT seat FROM bookings WHERE show_id = ?")) {
            query.setInt(1, show);
            Set<String> seats = new TreeSet<>();
            try (ResultSet rows = query.executeQuery()) {
                while (rows.next()) {
                    seats.add(rows.getString(1));
                }
            }
            return seats;
        }
    }

    public int cancel(int show, String customer) throws SQLException {
        try (PreparedStatement delete = connection.prepareStatement("DELETE FROM bookings WHERE show_id = ? AND customer = ?")) {
            delete.setInt(1, show);
            delete.setString(2, customer);
            return delete.executeUpdate();
        }
    }

    public Map<Integer, Integer> soldByShow() throws SQLException {
        String sql = "SELECT show_id, COUNT(*) FROM bookings GROUP BY show_id ORDER BY COUNT(*) DESC, show_id";
        try (PreparedStatement query = connection.prepareStatement(sql); ResultSet rows = query.executeQuery()) {
            Map<Integer, Integer> sold = new LinkedHashMap<>();
            while (rows.next()) {
                sold.put(rows.getInt(1), rows.getInt(2));
            }
            return sold;
        }
    }
}
