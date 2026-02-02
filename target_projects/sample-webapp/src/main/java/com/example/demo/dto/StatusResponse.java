package com.example.demo.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import java.time.LocalDateTime;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class StatusResponse {
    private String status;
    private String version;
    private Long uptime;
    private LocalDateTime timestamp;
    private DatabaseStatus database;
    private MemoryInfo memory;
    private SystemInfo system;
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class DatabaseStatus {
        private boolean connected;
        private String databaseType;
        private String url;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class MemoryInfo {
        private Long totalMemory;
        private Long freeMemory;
        private Long maxMemory;
        private Long usedMemory;
    }
    
    @Data
    @NoArgsConstructor
    @AllArgsConstructor
    public static class SystemInfo {
        private String javaVersion;
        private String osName;
        private String osVersion;
        private Integer availableProcessors;
    }
}