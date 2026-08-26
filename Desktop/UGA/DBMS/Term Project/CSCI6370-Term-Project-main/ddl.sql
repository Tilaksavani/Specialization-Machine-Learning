CREATE DATABASE IF NOT EXISTS forkboxd;
USE forkboxd;

-- Users created by the app (signup/login).
CREATE TABLE IF NOT EXISTS users (
    user_id INT NOT NULL AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    PRIMARY KEY (user_id),
    UNIQUE (username),
    UNIQUE (email)
);

-- Restaurants loaded from the Kaggle CSV.
-- 'categories' stores a comma-separated string e.g. "Burgers, American".
CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    categories VARCHAR(255),
    price_range VARCHAR(10),
    score DECIMAL(3,1),
    ratings INT,
    full_address VARCHAR(300),
    PRIMARY KEY (restaurant_id),
    INDEX idx_restaurants_price      (price_range),
    INDEX idx_restaurants_categories (categories(100))
);

-- Menu items loaded from the Kaggle menus CSV.
-- 'menu_section' is the section label e.g. "Extra Large Pizza".
CREATE TABLE IF NOT EXISTS menu_items (
    item_id INT NOT NULL AUTO_INCREMENT,
    restaurant_id INT NOT NULL,
    menu_section VARCHAR(150),
    item_name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(6,2),
    PRIMARY KEY (item_id),
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id) ON DELETE CASCADE,
    INDEX idx_menu_items_restaurant (restaurant_id)
);

-- Created when a user logs a dish they ate.
CREATE TABLE IF NOT EXISTS meal_logs (
    log_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    item_id INT NOT NULL,
    log_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    PRIMARY KEY (log_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)      ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES menu_items(item_id) ON DELETE CASCADE,
    INDEX idx_meal_logs_user (user_id),
    INDEX idx_meal_logs_item (item_id)
);

-- Created when a user reviews a restaurant (1-5 stars).
CREATE TABLE IF NOT EXISTS reviews (
    review_id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    restaurant_id INT NOT NULL,
    rating INT NOT NULL,
    review_text TEXT,
    review_date DATE NOT NULL DEFAULT (CURRENT_DATE),
    PRIMARY KEY (review_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants(restaurant_id) ON DELETE CASCADE,
    CONSTRAINT rating_range CHECK (rating BETWEEN 1 AND 5),
    INDEX idx_reviews_restaurant (restaurant_id),
    INDEX idx_reviews_user (user_id)
);
