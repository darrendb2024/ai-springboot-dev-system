package com.example.demo.service;

import com.example.demo.dto.StatusResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import javax.sql.DataSource;
import java.lang.management.ManagementFactory;
import java.lang.management.RuntimeMXBean;
import java.sql.Connection;
import java.time.LocalDateTime;

@Service
public class StatusService {
    
    @Value("${app.version:1.0.0}")
    private String appVersion;
    
    private final DataSource dataSource;
    private final long startTime = System.currentTimeMillis();
    
    public StatusService(DataSource dataSource) {
        this.dataSource = dataSource;
    }
    
    public StatusResponse getSystemStatus() {
        StatusResponse response = new StatusResponse();
        
        // Set basic information
        response.setStatus("UP");
        response.setVersion(appVersion);
        response.setTimestamp(LocalDateTime.now());
        response.setUptime((System.currentTimeMillis() - startTime) / 1000);
        
        // Set database status
        response.setDatabase(getDatabaseStatus());
        
        // Set memory information
        response.setMemory(getMemoryInfo());
        
        // Set system information
        response.setSystem(getSystemInfo());
        
        return response;
    }
    
    private StatusResponse.DatabaseStatus getDatabaseStatus() {
        try (Connection connection = dataSource.getConnection()) {
            boolean isConnected = connection.isValid(2); // 2 second timeout
            String url = connection.getMetaData().getURL();
            String dbType = connection.getMetaData().getDatabaseProductName();
            
            return new StatusResponse.DatabaseStatus(isConnected, dbType, url);
        } catch (Exception e) {
            return new StatusResponse.DatabaseStatus(false, "Unknown", "Not connected");
        }
    }
    
    private StatusResponse.MemoryInfo getMemoryInfo() {
        Runtime runtime = Runtime.getRuntime();
        long totalMemory = runtime.totalMemory();
        long freeMemory = runtime.freeMemory();
        long maxMemory = runtime.maxMemory();
        long usedMemory = totalMemory - freeMemory;
        
        return new StatusResponse.MemoryInfo(totalMemory, freeMemory, maxMemory, usedMemory);
    }
    
    private StatusResponse.SystemInfo getSystemInfo() {
        return new StatusResponse.SystemInfo(
            System.getProperty("java.version"),
            System.getProperty("os.name"),
            System.getProperty("os.version"),
            Runtime.getRuntime().availableProcessors()
        );
    }
}