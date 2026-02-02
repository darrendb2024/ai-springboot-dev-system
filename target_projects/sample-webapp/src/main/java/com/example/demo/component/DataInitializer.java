package com.example.demo.component;

import com.example.demo.entity.Role;
import com.example.demo.entity.User;
import com.example.demo.repository.RoleRepository;
import com.example.demo.repository.UserRepository;
import jakarta.annotation.PostConstruct;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

@Component
public class DataInitializer {
    
    private final UserRepository userRepository;
    private final RoleRepository roleRepository;
    private final PasswordEncoder passwordEncoder;
    
    public DataInitializer(UserRepository userRepository, 
                          RoleRepository roleRepository,
                          PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.roleRepository = roleRepository;
        this.passwordEncoder = passwordEncoder;
    }
    
    @PostConstruct
    public void init() {
        initRoles();
        initUsers();
    }
    
    private void initRoles() {
        if (roleRepository.count() == 0) {
            Role userRole = new Role(null, "ROLE_USER");
            Role adminRole = new Role(null, "ROLE_ADMIN");
            roleRepository.saveAll(List.of(userRole, adminRole));
            System.out.println("Initialized roles: ROLE_USER, ROLE_ADMIN");
        }
    }
    
    private void initUsers() {
        if (userRepository.count() == 0) {
            Role userRole = roleRepository.findByName("ROLE_USER").orElseThrow();
            Role adminRole = roleRepository.findByName("ROLE_ADMIN").orElseThrow();
            
            User user = new User(null, "user", 
                passwordEncoder.encode("password"), 
                "user@example.com", true, 
                new HashSet<>(Set.of(userRole)));
            
            User admin = new User(null, "admin", 
                passwordEncoder.encode("admin123"), 
                "admin@example.com", true, 
                new HashSet<>(Set.of(userRole, adminRole)));
            
            userRepository.saveAll(List.of(user, admin));
            System.out.println("Initialized users: user/password, admin/admin123");
        }
    }
}