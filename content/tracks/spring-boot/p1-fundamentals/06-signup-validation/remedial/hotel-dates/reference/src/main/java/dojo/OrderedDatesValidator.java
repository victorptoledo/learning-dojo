package dojo;

import jakarta.validation.ConstraintValidator;
import jakarta.validation.ConstraintValidatorContext;

public class OrderedDatesValidator implements ConstraintValidator<OrderedDates, StayRequest> {
    @Override
    public boolean isValid(StayRequest stay, ConstraintValidatorContext context) {
        if (stay.from() == null || stay.to() == null || stay.to().isAfter(stay.from())) {
            return true;
        }
        context.disableDefaultConstraintViolation();
        context.buildConstraintViolationWithTemplate(context.getDefaultConstraintMessageTemplate())
                .addPropertyNode("to")
                .addConstraintViolation();
        return false;
    }
}
