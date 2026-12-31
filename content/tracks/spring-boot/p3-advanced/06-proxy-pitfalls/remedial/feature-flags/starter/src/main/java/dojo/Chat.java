package dojo;

import org.springframework.stereotype.Component;

@Component
@Feature("chat")
public class Chat {
    public String say(String text) {
        return "said " + text;
    }

    @Feature("chat-video")
    public String call() {
        return "calling";
    }
}
