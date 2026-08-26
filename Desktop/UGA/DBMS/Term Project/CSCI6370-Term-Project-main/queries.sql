-- queries.sql
-- Notes: 1. The ? placeholders are used by Java PreparedStatement.

USE forkboxd;

-- Query 1: Authenticate a user during login.
-- URL path: POST /login
-- Used by: UserService.authenticate()
SELECT user_id, username, email, password_hash
FROM users
WHERE username = ?;

-- Query 2: Register a new user with a BCrypt password hash.
-- URL path: POST /register
-- Used by: UserService.registerUser()
INSERT INTO users (username, email, password_hash)
VALUES (?, ?, ?);

-- Query 3: Show trending restaurants based on meal logs from the last 7 days.
-- URL path: GET /
-- Used by: RestaurantService.getTrendingRestaurants()
SELECT
    r.restaurant_id,
    r.name,
    r.categories,
    r.price_range,
    r.score,
    r.ratings,
    r.full_address,
    COUNT(*) AS log_count
FROM restaurants r
JOIN menu_items mi ON r.restaurant_id = mi.restaurant_id
JOIN meal_logs ml ON mi.item_id = ml.item_id
WHERE ml.log_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
GROUP BY
    r.restaurant_id,
    r.name,
    r.categories,
    r.price_range,
    r.score,
    r.ratings,
    r.full_address
ORDER BY log_count DESC
LIMIT 10;

-- Query 4: Browse/search restaurants with optional price range and category keyword filters.
-- URL path: GET /restaurants?priceRange=?&keyword=?
-- Used by: RestaurantService.getRestaurants()
SELECT restaurant_id, name, categories, price_range, score, ratings, full_address
FROM restaurants
WHERE price_range = ?
  AND categories LIKE ?
ORDER BY name
LIMIT 100;

-- Query 4a: Browse/search restaurants with only price range filter.
-- URL path: GET /restaurants?priceRange=?
-- Used by: RestaurantService.getRestaurants()
SELECT restaurant_id, name, categories, price_range, score, ratings, full_address
FROM restaurants
WHERE price_range = ?
ORDER BY name
LIMIT 100;

-- Query 4b: Browse/search restaurants with only category keyword filter.
-- URL path: GET /restaurants?keyword=?
-- Used by: RestaurantService.getRestaurants()
SELECT restaurant_id, name, categories, price_range, score, ratings, full_address
FROM restaurants
WHERE categories LIKE ?
ORDER BY name
LIMIT 100;

-- Query 4c: Browse all restaurants when no filter is selected.
-- URL path: GET /restaurants
-- Used by: RestaurantService.getRestaurants()
SELECT restaurant_id, name, categories, price_range, score, ratings, full_address
FROM restaurants
ORDER BY name
LIMIT 100;

-- Query 5: View one restaurant and calculate its average user review rating.
-- URL path: GET /restaurants/{restaurantId}
-- Used by: RestaurantService.getRestaurantById()
SELECT
    r.restaurant_id,
    r.name,
    r.categories,
    r.price_range,
    r.score,
    r.ratings,
    r.full_address,
    AVG(rv.rating) AS avg_rating
FROM restaurants r
LEFT JOIN reviews rv ON r.restaurant_id = rv.restaurant_id
WHERE r.restaurant_id = ?
GROUP BY
    r.restaurant_id,
    r.name,
    r.categories,
    r.price_range,
    r.score,
    r.ratings,
    r.full_address;

-- Query 6: Show menu items for a selected restaurant.
-- URL path: GET /restaurants/{restaurantId}
-- Used by: RestaurantService.getMenuItemsByRestaurant()
SELECT item_id, restaurant_id, menu_section, item_name, description, price
FROM menu_items
WHERE restaurant_id = ?
ORDER BY menu_section, item_name;

-- Query 7: Show the top 3 most-logged dishes for a selected restaurant.
-- URL path: GET /restaurants/{restaurantId}
-- Used by: RestaurantService.getTopDishesByRestaurant()
SELECT
    mi.item_id,
    mi.restaurant_id,
    mi.menu_section,
    mi.item_name,
    mi.description,
    mi.price,
    COUNT(ml.log_id) AS log_count
FROM menu_items mi
JOIN meal_logs ml ON mi.item_id = ml.item_id
WHERE mi.restaurant_id = ?
GROUP BY
    mi.item_id,
    mi.restaurant_id,
    mi.menu_section,
    mi.item_name,
    mi.description,
    mi.price
ORDER BY log_count DESC
LIMIT 3;

-- Query 8: Log a meal for the currently logged-in user.
-- URL path: POST /logmeal
-- Used by: MealLogService.logMeal()
INSERT INTO meal_logs (user_id, item_id, log_date)
VALUES (?, ?, CURRENT_DATE);

-- Query 9: Show the logged-in user's food diary.
-- URL path: GET /diary
-- Used by: MealLogService.getMealLogsByUser()
SELECT
    ml.log_id,
    ml.log_date,
    mi.item_id,
    mi.item_name,
    mi.menu_section,
    mi.price,
    r.restaurant_id,
    r.name AS restaurant_name
FROM meal_logs ml
JOIN menu_items mi ON ml.item_id = mi.item_id
JOIN restaurants r ON mi.restaurant_id = r.restaurant_id
WHERE ml.user_id = ?
ORDER BY ml.log_date DESC, ml.log_id DESC;

-- Query 10: Delete one meal log owned by the current user.
-- URL path: POST /diary/delete
-- Used by: MealLogService.deleteMealLog()
DELETE FROM meal_logs
WHERE log_id = ?
  AND user_id = ?;

-- Query 11: Get profile statistics for the current user.
-- URL path: GET /profile
-- Used by: MealLogService.getUserStats()
SELECT
    COUNT(*) AS total_meals,
    COUNT(DISTINCT mi.restaurant_id) AS unique_restaurants
FROM meal_logs ml
JOIN menu_items mi ON ml.item_id = mi.item_id
WHERE ml.user_id = ?;

-- Query 12: Show all reviews for a selected restaurant.
-- URL path: GET /restaurants/{restaurantId}
-- Used by: ReviewService.getReviewsByRestaurant()
SELECT
    rv.review_id,
    rv.user_id,
    u.username,
    rv.restaurant_id,
    r.name AS restaurant_name,
    rv.rating,
    rv.review_text,
    rv.review_date
FROM reviews rv
JOIN users u ON rv.user_id = u.user_id
JOIN restaurants r ON rv.restaurant_id = r.restaurant_id
WHERE rv.restaurant_id = ?
ORDER BY rv.review_date DESC, rv.review_id DESC;

-- Query 13: Show all reviews written by the current user on the profile page.
-- URL path: GET /profile
-- Used by: ReviewService.getReviewsByUser()
SELECT
    rv.review_id,
    rv.user_id,
    u.username,
    rv.restaurant_id,
    r.name AS restaurant_name,
    rv.rating,
    rv.review_text,
    rv.review_date
FROM reviews rv
JOIN users u ON rv.user_id = u.user_id
JOIN restaurants r ON rv.restaurant_id = r.restaurant_id
WHERE rv.user_id = ?
ORDER BY rv.review_date DESC, rv.review_id DESC;

-- Query 14: Add a restaurant review.
-- URL path: POST /reviews/add
-- Used by: ReviewService.addReview()
INSERT INTO reviews (user_id, restaurant_id, rating, review_text, review_date)
VALUES (?, ?, ?, ?, CURRENT_DATE);

-- Query 15: Update a review owned by the current user.
-- URL path: POST /reviews/update
-- Used by: ReviewService.updateReview()
UPDATE reviews
SET rating = ?,
    review_text = ?
WHERE review_id = ?
  AND user_id = ?;

-- Query 16: Delete a review owned by the current user.
-- URL path: POST /reviews/delete
-- Used by: ReviewService.deleteReview()
DELETE FROM reviews
WHERE review_id = ?
  AND user_id = ?;
