package com.example.demo.controller;

import com.example.demo.dto.StatusResponse;
import com.example.demo.service.StatusService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class HelloController {
    
    private final StatusService statusService;
    
    public HelloController(StatusService statusService) {
        this.statusService = statusService;
    }
    
    @GetMapping("/hello")
    public String hello() {
        return "Hello from AI Development System!";
    }
    
    @GetMapping("/status")
    public StatusResponse status() {
        return statusService.getSystemStatus();
    }
    
    @GetMapping("/ping")
    public String ping() {
        return "pong";
    }
    
    @GetMapping("/health")
    public StatusResponse health() {
        return statusService.getSystemStatus();
    }
}