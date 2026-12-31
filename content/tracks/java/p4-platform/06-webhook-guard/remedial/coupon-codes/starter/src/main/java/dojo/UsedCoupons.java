package dojo;

/** Given: remembers the codes that were used. There is no implementation yet, so mock it. */
public interface UsedCoupons {
    boolean isUsed(String code);

    void markUsed(String code);
}
