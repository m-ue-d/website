#define SDL_MAIN_USE_CALLBACKS 1
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>

typedef struct {
    SDL_Window *window;
    SDL_Renderer *renderer;
    float x;
    float y;
} GameState;

SDL_AppResult SDL_AppInit(void **appstate, int argc, char **argv) {
    (void)argc;
    (void)argv;

    if (!SDL_Init(SDL_INIT_VIDEO)) {
        SDL_Log("SDL_Init failed: %s", SDL_GetError());
        return SDL_APP_FAILURE;
    }

    GameState *state = SDL_calloc(1, sizeof(GameState));
    if (!state) {
        return SDL_APP_FAILURE;
    }

    if (!SDL_CreateWindowAndRenderer("Ido and the souls of humanity", 960, 540, 0,
                                     &state->window, &state->renderer)) {
        SDL_Log("Window/Renderer creation failed: %s", SDL_GetError());
        SDL_free(state);
        return SDL_APP_FAILURE;
    }

    state->x = 450.0f;
    state->y = 240.0f;
    *appstate = state;
    return SDL_APP_CONTINUE;
}

SDL_AppResult SDL_AppEvent(void *appstate, SDL_Event *event) {
    GameState *state = (GameState *)appstate;

    if (event->type == SDL_EVENT_QUIT) {
        return SDL_APP_SUCCESS;
    }

    if (event->type == SDL_EVENT_KEY_DOWN) {
        const float step = 20.0f;
        if (event->key.key == SDLK_LEFT || event->key.key == SDLK_A) state->x -= step;
        if (event->key.key == SDLK_RIGHT || event->key.key == SDLK_D) state->x += step;
        if (event->key.key == SDLK_UP || event->key.key == SDLK_W) state->y -= step;
        if (event->key.key == SDLK_DOWN || event->key.key == SDLK_S) state->y += step;
    }

    return SDL_APP_CONTINUE;
}

SDL_AppResult SDL_AppIterate(void *appstate) {
    GameState *state = (GameState *)appstate;

    SDL_SetRenderDrawColor(state->renderer, 24, 28, 36, 255);
    SDL_RenderClear(state->renderer);

    SDL_FRect player = { state->x, state->y, 60.0f, 60.0f };
    SDL_SetRenderDrawColor(state->renderer, 80, 200, 140, 255);
    SDL_RenderFillRect(state->renderer, &player);

    SDL_RenderPresent(state->renderer);
    return SDL_APP_CONTINUE;
}

void SDL_AppQuit(void *appstate, SDL_AppResult result) {
    (void)result;
    GameState *state = (GameState *)appstate;
    if (state) {
        if (state->renderer) SDL_DestroyRenderer(state->renderer);
        if (state->window) SDL_DestroyWindow(state->window);
        SDL_free(state);
    }
}