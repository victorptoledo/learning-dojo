package dojo;

import jakarta.validation.ConstraintValidator;
import jakarta.validation.ConstraintValidatorContext;

public class OrderedDatesValidator implements ConstraintValidator<OrderedDates, StayRequest> {
    @Override
    public boolean isValid(StayRequest stay, ConstraintValidatorContext context) {
        throw new UnsupportedOperationException("todo isValid");
    }
}
