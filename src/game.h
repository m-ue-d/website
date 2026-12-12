#ifndef GAME_H
#define GAME_H

#include <stdio.h> 
#include <stdbool.h> 
#include <math.h>
#include <SDL3/SDL.h>
#include <SDL3_ttf/SDL_ttf.h>

#include "data/math_util.h"

typedef struct {
    SDL_Window *window;
    SDL_Renderer *renderer;
    Uint64 last_tick_ns;
} GameState;

typedef struct {
    Vec2 position;
    Vec2 velocity;
} Player;

extern Player player;
extern TTF_Font *font;

void init(void *appstate);

void closeGame();

void inputTick(void *appstate, SDL_Event *event);

void physicsTick(void *appstate);

void drawTick(void *appstate);

#endif