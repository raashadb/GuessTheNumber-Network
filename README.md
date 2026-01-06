# Guess The Number - Network Game

A multi-client number guessing game over TCP using binary search.

## Description

A networked guessing game where the server picks a random number between 1-100, and multiple clients compete to guess it. The client uses a binary search algorithm to efficiently find the number. The server uses `select()` to handle multiple simultaneous clients.

## How It Works

### Server
1. Picks a random number 1-100
2. Accepts multiple client connections
3. Responds to guesses with hints
4. Announces winner and ends game

### Client
1. Connects to server
2. Uses binary search strategy to guess
3. Sends structured messages (comparison type + number)
4. Exits on Win/Lose/End response

## Message Protocol

**Client → Server:** `(char, int)` struct
- `<`: number is lower than X
- `>`: number is higher than X
- `=`: guess equals X

**Server → Client:** `(char, int)` struct
- `I`: Yes (correct direction)
- `N`: No (wrong direction)
- `Y`: You Win!
- `K`: You Lose
- `V`: Game Ended

## Usage

```bash
# Start server
python server.py localhost 10000

# Connect client
python client.py localhost 10000
```

## Files

- `server.py` - Multi-client game server with select()
- `client.py` - Binary search guessing client
