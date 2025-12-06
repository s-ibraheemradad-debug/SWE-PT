"""
Script to easily add games and orders to the database.
Games added here will appear in the library page.
"""

import sqlite3
from datetime import datetime

def add_game(title, genre=None, price=0.00):
    """Add a new game to the database"""
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    
    # Get next available ID
    cur.execute("SELECT MAX(id) FROM games")
    max_id = cur.fetchone()[0]
    next_id = (max_id or 0) + 1
    
    cur.execute("""
        INSERT INTO games (id, title, genre, price)
        VALUES (?, ?, ?, ?)
    """, (next_id, title, genre, price))
    
    conn.commit()
    conn.close()
    print(f"✓ Added game: {title} (ID: {next_id})")
    return next_id

def add_order_for_user(user_id, game_ids, order_date=None, order_status='Completed'):
    """
    Add an order with games for a user.
    This will make the games appear in the library page.
    
    Args:
        user_id: The user ID (usually 1)
        game_ids: List of game IDs to add to the order
        order_date: Date string (YYYY-MM-DD) or None for today
        order_status: Status of the order
    """
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    
    # Get next available order ID
    cur.execute("SELECT MAX(id) FROM orders")
    max_id = cur.fetchone()[0]
    next_order_id = (max_id or 0) + 1
    
    # Use provided date or today
    if order_date is None:
        order_date = datetime.now().strftime("%Y-%m-%d")
    
    # Calculate total price
    total_price = 0.00
    for game_id in game_ids:
        cur.execute("SELECT price FROM games WHERE id = ?", (game_id,))
        result = cur.fetchone()
        if result and result[0]:
            total_price += result[0]
    
    # Create order
    cur.execute("""
        INSERT INTO orders (id, user_id, date, order_date, order_status, total_price)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (next_order_id, user_id, order_date, order_date, order_status, total_price))
    
    # Add order items
    for game_id in game_ids:
        cur.execute("SELECT price FROM games WHERE id = ?", (game_id,))
        result = cur.fetchone()
        price_at_purchase = result[0] if result and result[0] else 0.00
        
        cur.execute("""
            INSERT INTO order_items (order_id, game_id, quantity, price_at_purchase)
            VALUES (?, ?, 1, ?)
        """, (next_order_id, game_id, price_at_purchase))
    
    conn.commit()
    conn.close()
    print(f"✓ Added order #{next_order_id} for user {user_id} with {len(game_ids)} game(s)")
    print(f"  Date: {order_date}, Status: {order_status}, Total: ${total_price:.2f}")
    return next_order_id

def add_game_to_library(user_id, game_title, order_date=None):
    """
    Convenience function: Add a game and immediately create an order for it.
    This is the easiest way to make a game appear in the library.
    """
    # First, check if game exists
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    cur.execute("SELECT id FROM games WHERE title = ?", (game_title,))
    result = cur.fetchone()
    conn.close()
    
    if result:
        game_id = result[0]
        print(f"Game '{game_title}' already exists (ID: {game_id})")
    else:
        # Add the game first
        game_id = add_game(game_title)
    
    # Add order for this game
    order_id = add_order_for_user(user_id, [game_id], order_date)
    return game_id, order_id

# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("ADD GAMES TO LIBRARY")
    print("=" * 60)
    print()
    
    USER_ID = 1  # Default user ID (change if needed)
    
    # Example 1: Add a single game that will appear in library
    print("Example: Adding 'The Witcher 3' to library...")
    add_game_to_library(USER_ID, "The Witcher 3", "2024-06-01")
    print()
    
    # Example 2: Add multiple games in one order
    print("Example: Adding multiple games in one order...")
    # First add the games if they don't exist
    game1_id = add_game("Red Dead Redemption 2", "Action", 59.99)
    game2_id = add_game("GTA V", "Action", 29.99)
    # Then create an order with both
    add_order_for_user(USER_ID, [game1_id, game2_id], "2024-06-15")
    print()
    
    print("=" * 60)
    print("Done! Check your library page to see the new games.")
    print("=" * 60)
    print()
    print("To add more games, use:")
    print("  python3 add_to_library.py")
    print()
    print("Or in Python:")
    print("  from add_to_library import add_game_to_library")
    print("  add_game_to_library(1, 'Game Title', '2024-06-20')")

