# League Surrender Voting System

Web application inspired by the League of Legends surrender voting system.  
The project is built using Flask and Redis, and runs in Docker containers using `docker-compose`.

This project was created as part of a university assignment based on the Azure Voting App with Redis

------------------------------------------------------------------------------------------------------------


## Features

- 5-player surrender voting system
- AFK player handling
- Dynamic required votes based on active players
- Real-time vote state stored in Redis
- Resettable voting state
- Containerized architecture (Flask + Redis)

------------------------------------------------------------------------------------------------------------


## Technologies

- Python 3
- Flask
- Redis
- Docker & docker-compose
- HTML / CSS / JavaScript

------------------------------------------------------------------------------------------------------------


## Architecture

The application consists of two containers:

- **Web container**
  - Python + Flask
  - Handles UI, voting logic, REST API
- **Redis container**
  - Stores voting state, AFK players and votes
  - Acts as in-memory database

------------------------------------------------------------------------------------------------------------


## How to run
**docker-compose up --build**
and open **http://localhost:5000**
