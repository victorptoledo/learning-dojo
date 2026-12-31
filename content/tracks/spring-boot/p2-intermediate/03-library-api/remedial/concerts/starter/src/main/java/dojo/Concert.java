package dojo;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import java.time.LocalDate;

@Entity
public class Concert {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String band;
    private String city;
    // DAY is a reserved word in SQL, so the column has another name.
    @Column(name = "concert_day")
    private LocalDate day;

    private long priceCents;
    private boolean soldOut;

    protected Concert() {}

    public Concert(String band, String city, LocalDate day, long priceCents, boolean soldOut) {
        this.band = band;
        this.city = city;
        this.day = day;
        this.priceCents = priceCents;
        this.soldOut = soldOut;
    }

    public Long getId() {
        return id;
    }

    public String getBand() {
        return band;
    }

    public LocalDate getDay() {
        return day;
    }

    public long getPriceCents() {
        return priceCents;
    }

    public void setPriceCents(long priceCents) {
        this.priceCents = priceCents;
    }
}
