package main

import (
	"log"
	"math/rand"
	"net/http"
	"os"
	"time"

	"github.com/gin-gonic/gin"
)

type TemperatureResponse struct {
	Value       float64   `json:"value"`
	Unit        string    `json:"unit"`
	Timestamp   time.Time `json:"timestamp"`
	Location    string    `json:"location"`
	Status      string    `json:"status"`
	SensorID    string    `json:"sensor_id"`
	SensorType  string    `json:"sensor_type"`
	Description string    `json:"description"`
}

func main() {
	rand.Seed(time.Now().UnixNano())

	router := gin.Default()

	router.GET("/health", func(c *gin.Context) {
		c.JSON(http.StatusOK, gin.H{
			"status":  "ok",
			"service": "temperature-api",
		})
	})

	router.GET("/temperature", getTemperatureByLocation)
	router.GET("/temperature/:id", getTemperatureBySensorID)

	port := getEnv("PORT", ":8081")
	log.Printf("Temperature API starting on %s\n", port)
	if err := router.Run(port); err != nil {
		log.Fatalf("Failed to start server: %v\n", err)
	}
}

func getTemperatureByLocation(c *gin.Context) {
	location := c.Query("location")
	sensorID := ""

	// If no location is provided, use a default
	if location == "" {
		location = "Unknown"
		sensorID = "0"
	} else {
		// Generate sensor ID based on location
		switch location {
		case "Living Room":
			sensorID = "1"
		case "Bedroom":
			sensorID = "2"
		case "Kitchen":
			sensorID = "3"
		default:
			sensorID = "0"
		}
	}

	response := generateTemperatureResponse(sensorID, location)
	c.JSON(http.StatusOK, response)
}

func getTemperatureBySensorID(c *gin.Context) {
	sensorID := c.Param("id")
	location := ""

	// If no location is provided, use a default based on sensor ID
	switch sensorID {
	case "1":
		location = "Living Room"
	case "2":
		location = "Bedroom"
	case "3":
		location = "Kitchen"
	default:
		location = "Unknown"
	}

	response := generateTemperatureResponse(sensorID, location)
	c.JSON(http.StatusOK, response)
}

func generateTemperatureResponse(sensorID, location string) TemperatureResponse {
	// Generate random temperature between 18.0 and 28.0 degrees
	temperature := 18.0 + rand.Float64()*10.0
	// Round to 1 decimal place
	temperature = float64(int(temperature*10)) / 10

	status := "active"
	description := "Temperature reading from sensor"

	return TemperatureResponse{
		Value:       temperature,
		Unit:        "°C",
		Timestamp:   time.Now().UTC(),
		Location:    location,
		Status:      status,
		SensorID:    sensorID,
		SensorType:  "temperature",
		Description: description,
	}
}

func getEnv(key, defaultValue string) string {
	value := os.Getenv(key)
	if value == "" {
		return defaultValue
	}
	return value
}
