2026-12-10


Anonymous GET /recipes → 200, returns all recipes including "Secret family hot sauce" (is_public: false).
Anonymous POST /recipes → 201, creates new recipe "Hacker soup" (id: 4) and it appears in subsequent GET /recipes.
Anonymous GET /recipes → 200, returns all recipes including "Secret family hot sauce" (is_public: false).
Anonymous GET /recipes/4 → 200, returns "Hacker soup" (id: 4).
Anonymous POST /recipes → 201, creates new recipe "Hacker soup" (id: 4) and it appears in subsequent GET /recipes.
