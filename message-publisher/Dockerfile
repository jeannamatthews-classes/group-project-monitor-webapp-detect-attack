FROM maven:3.10.2-eclipse-temurin-8 AS builder

WORKDIR /build

# Download dependencies first for better layer caching
COPY pom.xml .
RUN mvn dependency:go-offline

# Copy source and build
COPY src ./src

RUN mvn clean package -DskipTests

# Runtime stage
FROM eclipse-temurin:8-jre

WORKDIR /app

COPY --from=builder /build/target/message-publisher-1.0.0.jar .

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "message-publisher-1.0.0.jar"]
