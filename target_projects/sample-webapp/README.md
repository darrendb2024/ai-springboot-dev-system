# Sample SpringBoot Web Application

This is a sample SpringBoot web application used for testing the AI Development System.

## Features

- SpringBoot 3.2.0
- Java 17
- H2 In-Memory Database
- Spring Data JPA
- REST API endpoints

## Endpoints

- `GET /api/hello` - Returns a hello message
- `GET /api/status` - Returns application status
- `/h2-console` - H2 Database console

## Running the Application

```bash
# Using Maven
mvn spring-boot:run

# Or build and run
mvn clean package
java -jar target/demo-0.0.1-SNAPSHOT.jar
```

## Building

```bash
mvn clean install
```

## Testing

```bash
mvn test
```

## Database

The application uses H2 in-memory database. Access the H2 console at:
- URL: http://localhost:8080/h2-console
- JDBC URL: jdbc:h2:mem:testdb
- Username: sa
- Password: (empty)

## AI Development System

This project is managed by the AI Development System. New features can be added using AI agents.

Example:
```bash
python src/main.py --task "Create a REST API for User management with CRUD operations"
```
