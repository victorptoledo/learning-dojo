package dojo;

import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Makes coupons. */
public class Coupons {
    private static final Pattern CODE = Pattern.compile("([PM])([0-9]{1,9})|F([0-9]{1,9}):(.+)");

    public static Coupon percent(int percent) {
        return cents -> cents - cents * percent / 100;
    }

    public static Coupon minus(long amount) {
        return cents -> Math.max(0, cents - amount);
    }

    public static Coupon from(long minimum, Coupon coupon) {
        return cents -> cents >= minimum ? coupon.apply(cents) : cents;
    }

    public static Coupon bestOf(List<Coupon> coupons) {
        return cents -> coupons.stream().mapToLong(coupon -> coupon.apply(cents)).min().orElse(cents);
    }

    public static Coupon parse(String code) {
        try {
            return read(code);
        } catch (IllegalArgumentException e) {
            throw new IllegalArgumentException("unknown coupon: " + code);
        }
    }

    private static Coupon read(String code) {
        Matcher parts = CODE.matcher(code == null ? "" : code);
        if (!parts.matches()) {
            throw new IllegalArgumentException();
        }
        if (parts.group(4) != null) {
            return from(Long.parseLong(parts.group(3)), read(parts.group(4)));
        }
        int number = Integer.parseInt(parts.group(2));
        if (parts.group(1).equals("M")) {
            return minus(number);
        }
        if (number > 100) {
            throw new IllegalArgumentException();
        }
        return percent(number);
    }
}
