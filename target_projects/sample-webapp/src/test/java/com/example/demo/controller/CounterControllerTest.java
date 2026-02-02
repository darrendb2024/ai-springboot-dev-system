package com.example.demo.controller;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * Unit tests for CounterController REST API
 */
@WebMvcTest(CounterController.class)
@ExtendWith(MockitoExtension.class)
class CounterControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @BeforeEach
    void setUp() {
        // Reset counter state before each test by calling reset endpoint
        try {
            mockMvc.perform(put("/api/counter/reset"));
        } catch (Exception e) {
            // Ignore reset errors in setup
        }
    }

    @Test
    void testGetCounter_initialValue_shouldReturnZero() throws Exception {
        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(content().contentType(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$.value").value(0));
    }

    @Test
    void testIncrementCounter_shouldIncreaseByOne() throws Exception {
        mockMvc.perform(post("/api/counter/increment"))
                .andExpect(status().isOk())
                .andExpect(content().contentType(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$.value").value(1));

        // Verify the value persisted
        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(1));
    }

    @Test
    void testDecrementCounter_shouldDecreaseByOne() throws Exception {
        // First increment to 1
        mockMvc.perform(post("/api/counter/increment"));
        
        // Then decrement back to 0
        mockMvc.perform(post("/api/counter/decrement"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(0));

        // Verify the value
        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(0));
    }

    @Test
    void testDecrementCounter_fromZero_shouldGoToNegativeOne() throws Exception {
        mockMvc.perform(post("/api/counter/decrement"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(-1));

        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(-1));
    }

    @Test
    void testResetCounter_shouldSetToZero() throws Exception {
        // Increment a few times
        mockMvc.perform(post("/api/counter/increment"));
        mockMvc.perform(post("/api/counter/increment"));
        mockMvc.perform(post("/api/counter/increment"));

        // Verify value is 3
        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(3));

        // Reset to 0
        mockMvc.perform(put("/api/counter/reset"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(0));

        // Verify reset worked
        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(0));
    }

    @Test
    void testMultipleIncrements_shouldAccumulate() throws Exception {
        mockMvc.perform(post("/api/counter/increment"));
        mockMvc.perform(post("/api/counter/increment"));
        mockMvc.perform(post("/api/counter/increment"));

        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(3));
    }

    @Test
    void testMixedOperations_shouldWorkCorrectly() throws Exception {
        // Sequence: +1, +1, -1, +1, reset
        mockMvc.perform(post("/api/counter/increment"));
        mockMvc.perform(post("/api/counter/increment"));
        mockMvc.perform(post("/api/counter/decrement"));
        mockMvc.perform(post("/api/counter/increment"));

        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(2));

        mockMvc.perform(put("/api/counter/reset"));

        mockMvc.perform(get("/api/counter"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.value").value(0));
    }

    @Test
    void testInvalidHttpMethod_shouldReturn405() throws Exception {
        // DELETE is not supported
        mockMvc.perform(delete("/api/counter"))
                .andExpect(status().isMethodNotAllowed());
    }

    @Test
    void testEndpointNotFound_shouldReturn404() throws Exception {
        mockMvc.perform(get("/api/nonexistent"))
                .andExpect(status().isNotFound());
    }
}