package main

import (
	"net/http"

	"github.com/gin-gonic/gin"
)

type tank struct {
	ID    string `json:"id"`
	Name  string `json:"name"`
	Power int    `json:"power"`
}

var tanks = []tank{
	{ID: "1", Name: "t-34", Power: 10},
	{ID: "2", Name: "Tiger", Power: 15},
	{ID: "3", Name: "IS-7", Power: 25},
}

func getTanks(c *gin.Context) {
	c.IndentedJSON(http.StatusOK, tanks)
}

func main() {
	router := gin.Default()
	router.GET("/tanks", getTanks)

	router.Run("0.0.0.0:8080")
}
