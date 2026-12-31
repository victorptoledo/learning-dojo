package dojo;

import jakarta.validation.Constraint;
import jakarta.validation.Payload;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/** The date "to" comes after the date "from". */
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
@Constraint(validatedBy = OrderedDatesValidator.class)
public @interface OrderedDates {
    String message() default "must be after the first day";

    Class<?>[] groups() default {};

    Class<? extends Payload>[] payload() default {};
}
