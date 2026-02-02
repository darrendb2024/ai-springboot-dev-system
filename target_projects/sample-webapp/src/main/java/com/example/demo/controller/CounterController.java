package com.example.demo.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * REST API for an in-memory counter (thread-safe).
 * GET /api/counter, POST increment/decrement, PUT reset.
 */
@RestController
@RequestMapping("/api")
public class CounterController {

    private final AtomicInteger counter = new AtomicInteger(0);

    @GetMapping("/counter")
    public ResponseEntity<Map<String, Integer>> getCounter() {
        return ResponseEntity.ok(Map.of("value", counter.get()));
    }

    @PostMapping("/counter/increment")
    public ResponseEntity<Map<String, Integer>> increment() {
        int value = counter.incrementAndGet();
        return ResponseEntity.ok(Map.of("value", value));
    }

    @PostMapping("/counter/decrement")
    public ResponseEntity<Map<String, Integer>> decrement() {
        int value = counter.decrementAndGet();
        return ResponseEntity.ok(Map.of("value", value));
    }

    @PutMapping("/counter/reset")
    public ResponseEntity<Map<String, Integer>> reset() {
        counter.set(0);
        return ResponseEntity.ok(Map.of("value", 0));
    }
}
