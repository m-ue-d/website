#include "game.h"

Player player = {0};
TTF_Font *font = NULL;

void init(void *appstate) {
    GameState *state = (GameState *)appstate;

    player = (Player){
        .position = { .x = 0.0f, .y = 0.0f },
        .velocity = { .x = 0.0f, .y = 0.0f }
    };
    state->last_tick_ns = SDL_GetTicksNS();

    font = TTF_OpenFont("assets/UltimatePixelFont.ttf", 32);
}

void closeGame() {
    TTF_CloseFont(font);
}

void inputTick(void *appstate, SDL_Event *event) {
    GameState *state = (GameState *)appstate;

    if (event->type == SDL_EVENT_KEY_DOWN) {
        if (event->key.key == SDLK_R) {
            player.position= (Vec2){.x = 0.0f, .y = 0.0f};
        }
    }
}

void physicsTick(void *appstate) {
    GameState *state = (GameState *)appstate;

    Uint64 now_ns = SDL_GetTicksNS();
    float dt = SDL_clamp((float)(now_ns - state->last_tick_ns)/1000000000.0f,0.0f,0.25f);
    state->last_tick_ns = now_ns;

    
    const bool *keys = SDL_GetKeyboardState(NULL);
    const float movementSpeed = 0.3f;
    if (keys[SDL_SCANCODE_LEFT] || keys[SDL_SCANCODE_A]) player.velocity.x -= movementSpeed;
    if (keys[SDL_SCANCODE_RIGHT] || keys[SDL_SCANCODE_D]) player.velocity.x += movementSpeed;
    if (keys[SDL_SCANCODE_UP] || keys[SDL_SCANCODE_W]) player.velocity.y -= movementSpeed;
    if (keys[SDL_SCANCODE_DOWN] || keys[SDL_SCANCODE_S]) player.velocity.y += movementSpeed;

    // movement
    player.position.x += player.velocity.x * dt;
    player.position.y += player.velocity.y * dt;

    // gravity
    player.velocity.y+= 5.0f * dt;

    // dampening
    const float damping_per_sec = 0.04f;
    float damping_factor = powf(damping_per_sec, dt);
    player.velocity.x *= damping_factor;
    player.velocity.y *= damping_factor;
}

void drawTick(void *appstate) {

    GameState *state = (GameState *)appstate;

    SDL_SetRenderDrawColor(state->renderer, 24, 28, 36, 255);
    SDL_RenderClear(state->renderer);

    SDL_FRect player_rect = { player.position.x, player.position.y, 60.0f, 60.0f };
    SDL_SetRenderDrawColor(state->renderer, 80, 200, 140, 255);
    SDL_RenderFillRect(state->renderer, &player_rect);


    SDL_Color white = {255, 255, 255, 255};
    
    char text[128];
    snprintf(text, sizeof(text), "PlayerPos: x: %.2f, y: %.2f", player.position.x, player.position.y);
    SDL_Surface *surface = TTF_RenderText_Blended(font, text, 0, white);

    // 3. Convert surface to texture and free the surface
    SDL_Texture *texture = SDL_CreateTextureFromSurface(state->renderer, surface);
    SDL_FRect dstRect = {100.0f, 100.0f, (float)surface->w, (float)surface->h};
    SDL_DestroySurface(surface);

    // 4. Inside your render loop:
    SDL_RenderTexture(state->renderer, texture, NULL, &dstRect);

    SDL_DestroyTexture(texture);

    SDL_RenderPresent(state->renderer);
}
