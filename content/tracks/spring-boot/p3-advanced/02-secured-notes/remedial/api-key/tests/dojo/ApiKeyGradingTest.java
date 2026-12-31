package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.mock.web.MockFilterChain;
import org.springframework.mock.web.MockHttpServletRequest;
import org.springframework.mock.web.MockHttpServletResponse;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

@SpringBootTest
@AutoConfigureMockMvc
class ApiKeyGradingTest {
    @Autowired
    MockMvc mvc;

    @AfterEach
    void clear() {
        SecurityContextHolder.clearContext();
    }

    void expect(MockHttpServletRequestBuilder request, String key, int status) throws Exception {
        mvc.perform(key == null ? request : request.header("X-Api-Key", key)).andExpect(status().is(status));
    }

    @Test
    void the_status_is_public_but_a_wrong_key_is_still_wrong() throws Exception {
        expect(get("/status"), null, 200);
        expect(get("/status"), "robot-key", 200);
        expect(get("/status"), "guess", 401);
    }

    @Test
    void no_key_and_a_wrong_key_are_401() throws Exception {
        expect(get("/doors/7"), null, 401);
        expect(get("/doors/7"), "guess", 401);
        expect(get("/doors/7"), "", 401);
        expect(post("/doors/7/open"), null, 401);
        expect(get("/doors/7"), "reader-key", 200);
    }

    @Test
    void only_an_operator_opens_doors() throws Exception {
        expect(post("/doors/7/open"), "reader-key", 403);
        mvc.perform(post("/doors/7/open").header("X-Api-Key", "robot-key"))
                .andExpect(status().isOk()).andExpect(content().string("robot opened 7"));
    }

    @Test
    void nothing_is_remembered_between_requests() throws Exception {
        var session = mvc.perform(get("/doors/7").header("X-Api-Key", "robot-key")).andExpect(status().isOk())
                .andReturn().getRequest().getSession(false);
        assertNull(session, "a session was created");
        expect(get("/doors/7"), null, 401);
    }

    @Test
    void the_authentication_has_the_roles_and_not_the_key() throws Exception {
        var seen = new Authentication[1];
        var request = new MockHttpServletRequest("GET", "/doors/7");
        request.addHeader("X-Api-Key", "robot-key");
        new ApiKeyFilter(new KeyStore()).doFilter(request, new MockHttpServletResponse(),
                (req, res) -> seen[0] = SecurityContextHolder.getContext().getAuthentication());
        assertEquals("robot", seen[0].getName());
        assertNull(seen[0].getCredentials());
        assertEquals(List.of("ROLE_OPERATOR", "ROLE_VIEWER"),
                seen[0].getAuthorities().stream().map(GrantedAuthority::getAuthority).sorted().toList());
    }

    @Test
    void a_wrong_key_stops_the_chain() throws Exception {
        var request = new MockHttpServletRequest("GET", "/status");
        request.addHeader("X-Api-Key", "guess");
        var response = new MockHttpServletResponse();
        var chain = new MockFilterChain();
        new ApiKeyFilter(new KeyStore()).doFilter(request, response, chain);
        assertEquals(401, response.getStatus());
        assertNull(chain.getRequest(), "the chain went on");
    }
}
