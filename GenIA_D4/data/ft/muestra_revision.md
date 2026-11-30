# Muestra para revisión manual del dataset del Navegante

50 ejemplos elegidos al azar (semilla 7) de `train.jsonl`. Leyenda: P = posición, M = meta, # = muro, v = visitada, . = libre.
Por cada ejemplo, marquen en `muestra_revision.csv`: `correcta` (sí/no), `revisor` y una nota si algo falla.

## Ejemplo 153 — laberinto semilla 100093, tipo `reintento`

Posición (2, 8), meta (8, 5), distancia BFS 9

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . v v v v
  1  . # . # # # . # v
  2  . # . # . # . # P
  3  . # . # . # . # .
  4  . # . # . # . # .
  5  . # . # . # . # .
  6  . # . . . . . . .
  7  . # # # # # . # .
  8  . . . . . M . . .

- Arriba: (1, 8) -> valor 0 [libre] (ya visitada)
- Abajo: (3, 8) -> valor 0 [libre]
- Izquierda: (2, 7) -> valor 1 [muro]
- Derecha: fuera del mapa
```
Corrección recibida: Izquierda (2, 7) es un muro (valor 1)

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (3, 8) | valor: 0 | adyacente: sí`

## Ejemplo 190 — laberinto semilla 100082, tipo `ruta_optima`

Posición (4, 4), meta (7, 0), distancia BFS 9

```
     0 1 2 3 4 5 6 7 8
  0  . . v v v # . . .
  1  # # # # v # . # .
  2  . . . # v # . . .
  3  . # # # v # . # .
  4  . # . . P # . . .
  5  . # . # # # # # .
  6  . # . . . # . . .
  7  M # . # . # . # .
  8  . . . . . . . # .

- Arriba: (3, 4) -> valor 0 [libre] (ya visitada)
- Abajo: (5, 4) -> valor 1 [muro]
- Izquierda: (4, 3) -> valor 0 [libre]
- Derecha: (4, 5) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Izquierda | (4, 3) | valor: 0 | adyacente: sí`

## Ejemplo 197 — laberinto semilla 100095, tipo `reintento`

Posición (7, 8), meta (3, 4), distancia BFS 18

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # # # # # # # .
  2  . . . . . . . # .
  3  . # # # M # . # .
  4  . . . . . . . . .
  5  . # # # # # # # #
  6  . . . . . . . # v
  7  . # # # . # . # P
  8  . . . . . # . . v

- Arriba: (6, 8) -> valor 0 [libre] (ya visitada)
- Abajo: (8, 8) -> valor 0 [libre] (ya visitada)
- Izquierda: (7, 7) -> valor 1 [muro]
- Derecha: fuera del mapa
```
Corrección recibida: Izquierda (7, 7) es un muro (valor 1). Celdas libres: Arriba (6, 8), Abajo (8, 8).

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Abajo | (8, 8) | valor: 0 | adyacente: sí`

## Ejemplo 203 — laberinto semilla 100084, tipo `ruta_optima`

Posición (2, 6), meta (2, 7), distancia BFS 1

```
     0 1 2 3 4 5 6 7 8
  0  . # v v v v v . .
  1  . # v # # # v # #
  2  . . . . . # P M .
  3  . # # # # # # # .
  4  . . . . . . . # .
  5  . # # # # # . # .
  6  . . . . . # . . .
  7  . # # # . # # # .
  8  . . . . . . . . .

- Arriba: (1, 6) -> valor 0 [libre] (ya visitada)
- Abajo: (3, 6) -> valor 1 [muro]
- Izquierda: (2, 5) -> valor 1 [muro]
- Derecha: (2, 7) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Derecha | (2, 7) | valor: 0 | adyacente: sí`

## Ejemplo 237 — laberinto semilla 100186, tipo `desvio`

Posición (8, 4), meta (2, 5), distancia BFS 7

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . # . . .
  1  # # # # . # . # #
  2  . . . # . M . . .
  3  . # . # . # . # .
  4  . # . # . . . . .
  5  v # # # . # . # .
  6  v v v # . # . # .
  7  v # v # . # # # .
  8  v # v v P v . . .

- Arriba: (7, 4) -> valor 0 [libre]
- Abajo: fuera del mapa
- Izquierda: (8, 3) -> valor 0 [libre] (ya visitada)
- Derecha: (8, 5) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (7, 4) | valor: 0 | adyacente: sí`

## Ejemplo 242 — laberinto semilla 100119, tipo `desvio`

Posición (1, 8), meta (7, 2), distancia BFS 14

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . # . v v
  1  # # . # . # . # P
  2  . # . # . . . # .
  3  . # . # # # # # .
  4  . . . # . . . . .
  5  . # . # . # # # .
  6  . . . # . # . . .
  7  . # M # . # . # #
  8  . . . . . . . . .

- Arriba: (0, 8) -> valor 0 [libre] (ya visitada)
- Abajo: (2, 8) -> valor 0 [libre]
- Izquierda: (1, 7) -> valor 1 [muro]
- Derecha: fuera del mapa
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (2, 8) | valor: 0 | adyacente: sí`

## Ejemplo 253 — laberinto semilla 100051, tipo `desvio`

Posición (0, 5), meta (4, 6), distancia BFS 5

```
     0 1 2 3 4 5 6 7 8
  0  . # . # v P . . .
  1  . # . # v # . # .
  2  . . . # v # . . .
  3  . # . # v # . # .
  4  . # . . v # M # .
  5  . # . # # # . # .
  6  . # . . . . . # .
  7  . # . # # # # # .
  8  . . . # . . . . .

- Arriba: fuera del mapa
- Abajo: (1, 5) -> valor 1 [muro]
- Izquierda: (0, 4) -> valor 0 [libre] (ya visitada)
- Derecha: (0, 6) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo y Derecha | Elijo: Derecha | (0, 6) | valor: 0 | adyacente: sí`

## Ejemplo 286 — laberinto semilla 100115, tipo `reintento`

Posición (4, 3), meta (8, 1), distancia BFS 6

```
     0 1 2 3 4 5 6 7 8
  0  . . . # v v v # .
  1  # # . # v # . # .
  2  . . . . v # . # .
  3  . # # # v # . # .
  4  . . . P v # . . .
  5  . # . # # # # # .
  6  . . . # . . . . .
  7  # # . # . # # # #
  8  . M . . . . . . .

- Arriba: (3, 3) -> valor 1 [muro]
- Abajo: (5, 3) -> valor 1 [muro]
- Izquierda: (4, 2) -> valor 0 [libre]
- Derecha: (4, 4) -> valor 0 [libre] (ya visitada)
```
Corrección recibida: Abajo (5, 3) es un muro (valor 1). Celdas libres: Izquierda (4, 2), Derecha (4, 4).

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Izquierda | (4, 2) | valor: 0 | adyacente: sí`

## Ejemplo 296 — laberinto semilla 100182, tipo `ruta_optima`

Posición (0, 5), meta (7, 0), distancia BFS 12

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . P . . .
  1  . # . # # # # # .
  2  . . . # . . . . .
  3  # # . # . # # # .
  4  . # . . . # . . .
  5  . # . # # # . # .
  6  . . . # . . . # .
  7  M # # # # # . # .
  8  . . . . . . . . .

- Arriba: fuera del mapa
- Abajo: (1, 5) -> valor 1 [muro]
- Izquierda: (0, 4) -> valor 0 [libre]
- Derecha: (0, 6) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Izquierda | (0, 4) | valor: 0 | adyacente: sí`

## Ejemplo 352 — laberinto semilla 100284, tipo `desvio`

Posición (4, 4), meta (3, 8), distancia BFS 13

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # . # . # . # .
  2  . # . . . . . # .
  3  . # . # # # . # M
  4  . # . . P # . . .
  5  . # # # v # # # #
  6  . . . # v v v # .
  7  . # # # # # v # .
  8  . . . . . . v v v

- Arriba: (3, 4) -> valor 1 [muro]
- Abajo: (5, 4) -> valor 0 [libre] (ya visitada)
- Izquierda: (4, 3) -> valor 0 [libre]
- Derecha: (4, 5) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Izquierda | (4, 3) | valor: 0 | adyacente: sí`

## Ejemplo 371 — laberinto semilla 100097, tipo `desvio`

Posición (6, 6), meta (8, 1), distancia BFS 7

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . # . . .
  1  # # # # . # v # .
  2  . . . . . # v # .
  3  . # # # . # v # .
  4  . # . . . # v # .
  5  . # . # . # v # .
  6  . # . . . . P # .
  7  . # # # . # # # .
  8  . M . . . . . . .

- Arriba: (5, 6) -> valor 0 [libre] (ya visitada)
- Abajo: (7, 6) -> valor 1 [muro]
- Izquierda: (6, 5) -> valor 0 [libre]
- Derecha: (6, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Izquierda | (6, 5) | valor: 0 | adyacente: sí`

## Ejemplo 385 — laberinto semilla 100232, tipo `desvio`

Posición (0, 3), meta (0, 5), distancia BFS 2

```
     0 1 2 3 4 5 6 7 8
  0  . # v P . M . # .
  1  v # v # # # . # .
  2  v v v v . # . . .
  3  v # # # . # # # .
  4  . . . # . . . . .
  5  # # . # # # . # .
  6  . # . . . . . # .
  7  . # . # # # # # .
  8  . . . . . . . . .

- Arriba: fuera del mapa
- Abajo: (1, 3) -> valor 1 [muro]
- Izquierda: (0, 2) -> valor 0 [libre] (ya visitada)
- Derecha: (0, 4) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Derecha | (0, 4) | valor: 0 | adyacente: sí`

## Ejemplo 482 — laberinto semilla 100239, tipo `desvio`

Posición (4, 4), meta (2, 0), distancia BFS 6

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . # .
  1  . # # # # # . # .
  2  M . . . . # . . .
  3  . # # # . # # # .
  4  . . . . P v v # .
  5  . # # # . # v # .
  6  . # . . . # v . .
  7  . # . # # # # # .
  8  . # . . . . . . .

- Arriba: (3, 4) -> valor 0 [libre]
- Abajo: (5, 4) -> valor 0 [libre]
- Izquierda: (4, 3) -> valor 0 [libre]
- Derecha: (4, 5) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (3, 4) | valor: 0 | adyacente: sí`

## Ejemplo 507 — laberinto semilla 100252, tipo `desvio`

Posición (8, 4), meta (0, 3), distancia BFS 21

```
     0 1 2 3 4 5 6 7 8
  0  . . . M . . . . .
  1  # # # # # # . # .
  2  . . . . . # . . .
  3  # # . # . # # # .
  4  . . . # . . . . .
  5  . # # # . # # # .
  6  . # . . . . . . .
  7  . # . # # # # # #
  8  . . . . P . . . .

- Arriba: (7, 4) -> valor 1 [muro]
- Abajo: fuera del mapa
- Izquierda: (8, 3) -> valor 0 [libre]
- Derecha: (8, 5) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (8, 3) | valor: 0 | adyacente: sí`

## Ejemplo 545 — laberinto semilla 100146, tipo `desvio`

Posición (4, 4), meta (5, 8), distancia BFS 7

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . . . . .
  1  # # . # # # . # .
  2  . # . # . . . . .
  3  . # v # . # # # .
  4  . # v v P . . # .
  5  . # # # # # . # M
  6  . . . . . . . . .
  7  . # . # # # # # #
  8  . . . . . . . . .

- Arriba: (3, 4) -> valor 0 [libre]
- Abajo: (5, 4) -> valor 1 [muro]
- Izquierda: (4, 3) -> valor 0 [libre] (ya visitada)
- Derecha: (4, 5) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo y Derecha | Elijo: Derecha | (4, 5) | valor: 0 | adyacente: sí`

## Ejemplo 590 — laberinto semilla 100014, tipo `desvio`

Posición (6, 6), meta (1, 4), distancia BFS 7

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . . .
  1  . # # # M # # # #
  2  . . . # . . . . .
  3  # # . # . # # # .
  4  . # . # . . . # .
  5  . # . # . # . # .
  6  . . . . v v P # .
  7  . # # # v # # # .
  8  . . . v v v . . .

- Arriba: (5, 6) -> valor 0 [libre]
- Abajo: (7, 6) -> valor 1 [muro]
- Izquierda: (6, 5) -> valor 0 [libre] (ya visitada)
- Derecha: (6, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (5, 6) | valor: 0 | adyacente: sí`

## Ejemplo 617 — laberinto semilla 100239, tipo `desvio`

Posición (2, 3), meta (2, 0), distancia BFS 3

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . # .
  1  . # # # # # . # .
  2  M . . P v # . . .
  3  . # # # v # # # .
  4  . . . . v v v # .
  5  . # # # v # v # .
  6  . # . v v # v . .
  7  . # . # # # # # .
  8  . # . . . . . . .

- Arriba: (1, 3) -> valor 1 [muro]
- Abajo: (3, 3) -> valor 1 [muro]
- Izquierda: (2, 2) -> valor 0 [libre]
- Derecha: (2, 4) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Izquierda | Elijo: Izquierda | (2, 2) | valor: 0 | adyacente: sí`

## Ejemplo 879 — laberinto semilla 100078, tipo `ruta_optima`

Posición (8, 6), meta (5, 0), distancia BFS 9

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . . . . .
  1  # # . # # # . # #
  2  . # . . . # . . .
  3  . # # # . # . # .
  4  . # . . . # . # .
  5  M # . # # # . # .
  6  . . . # . . . # .
  7  . # . # . # . # .
  8  . . . . . . P v .

- Arriba: (7, 6) -> valor 0 [libre]
- Abajo: fuera del mapa
- Izquierda: (8, 5) -> valor 0 [libre]
- Derecha: (8, 7) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (8, 5) | valor: 0 | adyacente: sí`

## Ejemplo 905 — laberinto semilla 100251, tipo `desvio`

Posición (8, 2), meta (6, 2), distancia BFS 2

```
     0 1 2 3 4 5 6 7 8
  0  . # . . v v v v v
  1  . # # # # # # # v
  2  . . . . . . . # v
  3  # # # # # # . # v
  4  . . . . . . . # v
  5  . # # # # # . # v
  6  . . M # . . . . v
  7  # # . # . # . # v
  8  . . P v v v v v v

- Arriba: (7, 2) -> valor 0 [libre]
- Abajo: fuera del mapa
- Izquierda: (8, 1) -> valor 0 [libre]
- Derecha: (8, 3) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba | Elijo: Arriba | (7, 2) | valor: 0 | adyacente: sí`

## Ejemplo 914 — laberinto semilla 100068, tipo `desvio`

Posición (1, 0), meta (6, 4), distancia BFS 35

```
     0 1 2 3 4 5 6 7 8
  0  v v v . . # . . .
  1  P # v # . # . # .
  2  v v v # . . . # .
  3  # # # # # # # # .
  4  . . . . . # . . .
  5  . # # # . # . # #
  6  . . . . M # . . .
  7  . # . # # # # # .
  8  . . . . . . . . .

- Arriba: (0, 0) -> valor 0 [libre] (ya visitada)
- Abajo: (2, 0) -> valor 0 [libre] (ya visitada)
- Izquierda: fuera del mapa
- Derecha: (1, 1) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo y Derecha | Elijo: Arriba | (0, 0) | valor: 0 | adyacente: sí`

## Ejemplo 985 — laberinto semilla 100208, tipo `desvio`

Posición (5, 6), meta (6, 2), distancia BFS 9

```
     0 1 2 3 4 5 6 7 8
  0  . # v . . . . . .
  1  . # v # # # # # .
  2  . # v # . . . # .
  3  . # v # v # # # .
  4  . # v v v v v v .
  5  . # # # # # P # .
  6  . . M # . . . . .
  7  # # . # . # # # .
  8  . . . . . . . . .

- Arriba: (4, 6) -> valor 0 [libre] (ya visitada)
- Abajo: (6, 6) -> valor 0 [libre]
- Izquierda: (5, 5) -> valor 1 [muro]
- Derecha: (5, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (6, 6) | valor: 0 | adyacente: sí`

## Ejemplo 1186 — laberinto semilla 100274, tipo `desvio`

Posición (7, 6), meta (2, 5), distancia BFS 10

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  . # # # # # # # .
  2  . . . . . M . . .
  3  # # # # # # # # .
  4  . . . # . . . . .
  5  . # # # . # # # .
  6  . . . . . # . . .
  7  . # # # # # P # .
  8  . . v v v v v . .

- Arriba: (6, 6) -> valor 0 [libre]
- Abajo: (8, 6) -> valor 0 [libre] (ya visitada)
- Izquierda: (7, 5) -> valor 1 [muro]
- Derecha: (7, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (6, 6) | valor: 0 | adyacente: sí`

## Ejemplo 1326 — laberinto semilla 100149, tipo `desvio`

Posición (0, 7), meta (0, 8), distancia BFS 1

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . # v P M
  1  . # . # . # v # .
  2  . . . # . # v # .
  3  . # # # . # v # #
  4  . . . # . . v v v
  5  . # # # . # # # v
  6  . . . . . # . . v
  7  . # # # . # . # .
  8  . . . . . . . # .

- Arriba: fuera del mapa
- Abajo: (1, 7) -> valor 1 [muro]
- Izquierda: (0, 6) -> valor 0 [libre] (ya visitada)
- Derecha: (0, 8) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Derecha | (0, 8) | valor: 0 | adyacente: sí`

## Ejemplo 1497 — laberinto semilla 100273, tipo `desvio`

Posición (4, 8), meta (2, 5), distancia BFS 5

```
     0 1 2 3 4 5 6 7 8
  0  v v v # . . . . .
  1  . # v # . # # # .
  2  v v v # . M . # .
  3  v # # # # # . # #
  4  v v v v v # . . P
  5  # # # # v # # # v
  6  . . . . v v v v v
  7  . # . # # # # # .
  8  . . . . . . . . .

- Arriba: (3, 8) -> valor 1 [muro]
- Abajo: (5, 8) -> valor 0 [libre] (ya visitada)
- Izquierda: (4, 7) -> valor 0 [libre]
- Derecha: fuera del mapa
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (4, 7) | valor: 0 | adyacente: sí`

## Ejemplo 1617 — laberinto semilla 100102, tipo `desvio`

Posición (5, 6), meta (8, 1), distancia BFS 8

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . . .
  1  . # # # # # . # #
  2  . . . . . # . . .
  3  # # . # . # # # .
  4  . . . . . # . . .
  5  . # # # # # P # .
  6  . . . . . v v # .
  7  . # . # . # # # .
  8  . M . . . # . . .

- Arriba: (4, 6) -> valor 0 [libre]
- Abajo: (6, 6) -> valor 0 [libre] (ya visitada)
- Izquierda: (5, 5) -> valor 1 [muro]
- Derecha: (5, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (6, 6) | valor: 0 | adyacente: sí`

## Ejemplo 1624 — laberinto semilla 100136, tipo `desvio`

Posición (1, 8), meta (8, 2), distancia BFS 13

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . . .
  1  . # # # . # . # P
  2  . . . . . . . # v
  3  # # # # # # # # v
  4  . . . . . . . . .
  5  . # # # # # . # #
  6  . # . . . # . # .
  7  . # . # . # . # .
  8  . . M . . . . . .

- Arriba: (0, 8) -> valor 0 [libre]
- Abajo: (2, 8) -> valor 0 [libre] (ya visitada)
- Izquierda: (1, 7) -> valor 1 [muro]
- Derecha: fuera del mapa
```

**Respuesta (etiqueta):** `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (2, 8) | valor: 0 | adyacente: sí`

## Ejemplo 1712 — laberinto semilla 100187, tipo `ruta_optima`

Posición (3, 4), meta (2, 6), distancia BFS 7

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . . . # .
  1  # # . # . # . # .
  2  . # . . . # M . .
  3  . # # # P # # # .
  4  . . v v v . . # .
  5  . # v # . # . # .
  6  . # v # . # . # .
  7  . # v # . # # # .
  8  . . v . . . . . .

- Arriba: (2, 4) -> valor 0 [libre]
- Abajo: (4, 4) -> valor 0 [libre] (ya visitada)
- Izquierda: (3, 3) -> valor 1 [muro]
- Derecha: (3, 5) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (2, 4) | valor: 0 | adyacente: sí`

## Ejemplo 1716 — laberinto semilla 100261, tipo `desvio`

Posición (2, 8), meta (0, 8), distancia BFS 2

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . # M
  1  # # # # # # . # .
  2  . . . . . . . . P
  3  . # # # # # # # v
  4  . . . # . . . # v
  5  . # . # . # v # v
  6  . . . . . # v v v
  7  . # # # # # # # .
  8  . . . . . . . . .

- Arriba: (1, 8) -> valor 0 [libre]
- Abajo: (3, 8) -> valor 0 [libre] (ya visitada)
- Izquierda: (2, 7) -> valor 0 [libre]
- Derecha: fuera del mapa
```

**Respuesta (etiqueta):** `Meta hacia: Arriba | Elijo: Arriba | (1, 8) | valor: 0 | adyacente: sí`

## Ejemplo 1738 — laberinto semilla 100201, tipo `ruta_optima`

Posición (7, 4), meta (6, 1), distancia BFS 8

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  . # . # # # # # .
  2  . . . # . . . . .
  3  . # # # . # # # .
  4  . # . . . # . . .
  5  . # . # . # . # #
  6  . M . # . # . # .
  7  # # # # P # . # .
  8  . . . . v v v v v

- Arriba: (6, 4) -> valor 0 [libre]
- Abajo: (8, 4) -> valor 0 [libre] (ya visitada)
- Izquierda: (7, 3) -> valor 1 [muro]
- Derecha: (7, 5) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (6, 4) | valor: 0 | adyacente: sí`

## Ejemplo 1776 — laberinto semilla 100035, tipo `ruta_optima`

Posición (6, 5), meta (1, 4), distancia BFS 10

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # # # M # . # .
  2  . # . . . # . . .
  3  . # . # # # # # .
  4  . # . # . . . # .
  5  . # . # . # . # .
  6  . # . . . P v # .
  7  . # # # # # v # .
  8  v v v v v v v . .

- Arriba: (5, 5) -> valor 1 [muro]
- Abajo: (7, 5) -> valor 1 [muro]
- Izquierda: (6, 4) -> valor 0 [libre]
- Derecha: (6, 6) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (6, 4) | valor: 0 | adyacente: sí`

## Ejemplo 2078 — laberinto semilla 100229, tipo `desvio`

Posición (7, 6), meta (0, 2), distancia BFS 17

```
     0 1 2 3 4 5 6 7 8
  0  . . M # . . . . .
  1  . # . # # # . # .
  2  . # . . . . . . .
  3  . # . # # # # # .
  4  . . . . . . . . .
  5  . # # # # # # # #
  6  . # . . . . v v v
  7  . # # # # # P # v
  8  . . . . . . . # v

- Arriba: (6, 6) -> valor 0 [libre] (ya visitada)
- Abajo: (8, 6) -> valor 0 [libre]
- Izquierda: (7, 5) -> valor 1 [muro]
- Derecha: (7, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Abajo | (8, 6) | valor: 0 | adyacente: sí`

## Ejemplo 2194 — laberinto semilla 100084, tipo `desvio`

Posición (6, 0), meta (0, 6), distancia BFS 12

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . M . .
  1  . # . # # # . # #
  2  . . . . . # . . .
  3  . # # # # # # # .
  4  . . . . . . . # .
  5  . # # # # # . # .
  6  P v v v v # . . .
  7  . # # # v # # # .
  8  . . . . . . . . .

- Arriba: (5, 0) -> valor 0 [libre]
- Abajo: (7, 0) -> valor 0 [libre]
- Izquierda: fuera del mapa
- Derecha: (6, 1) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (5, 0) | valor: 0 | adyacente: sí`

## Ejemplo 2214 — laberinto semilla 100280, tipo `desvio`

Posición (6, 4), meta (6, 8), distancia BFS 4

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . . .
  1  . # . # # # # # .
  2  v # v # . # . . .
  3  v # v # . # . # #
  4  v v v # . # . # .
  5  # # v # . # . # .
  6  . v v v P . . . M
  7  . # # # . # # # .
  8  . . . . . . . . .

- Arriba: (5, 4) -> valor 0 [libre]
- Abajo: (7, 4) -> valor 0 [libre]
- Izquierda: (6, 3) -> valor 0 [libre] (ya visitada)
- Derecha: (6, 5) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Derecha | (6, 5) | valor: 0 | adyacente: sí`

## Ejemplo 2257 — laberinto semilla 100047, tipo `desvio`

Posición (8, 0), meta (6, 2), distancia BFS 8

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . . . . .
  1  # # . # . # # # .
  2  . . . . . . . # .
  3  . # . # . # . # .
  4  . # . . . . . # .
  5  . # # # # # . # #
  6  . . M . . # . . .
  7  # # # # . # # # .
  8  P v v . . . . . .

- Arriba: (7, 0) -> valor 1 [muro]
- Abajo: fuera del mapa
- Izquierda: fuera del mapa
- Derecha: (8, 1) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Derecha | (8, 1) | valor: 0 | adyacente: sí`

## Ejemplo 2280 — laberinto semilla 100041, tipo `desvio`

Posición (4, 7), meta (6, 8), distancia BFS 3

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . . .
  1  . # . # # # . # .
  2  . . . # v # . . .
  3  # # # # v # . # #
  4  . . . . v v v P v
  5  . # . # # # # # v
  6  . # . . . # . . M
  7  . # # # . # . # #
  8  . . . . . . . . .

- Arriba: (3, 7) -> valor 1 [muro]
- Abajo: (5, 7) -> valor 1 [muro]
- Izquierda: (4, 6) -> valor 0 [libre] (ya visitada)
- Derecha: (4, 8) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Abajo y Derecha | Elijo: Derecha | (4, 8) | valor: 0 | adyacente: sí`

## Ejemplo 2316 — laberinto semilla 100234, tipo `desvio`

Posición (1, 2), meta (0, 0), distancia BFS 5

```
     0 1 2 3 4 5 6 7 8
  0  M # v . . . . . .
  1  . # P # # # # # .
  2  . . v v v . . # .
  3  . # # # # # . # .
  4  . . . . . # . . .
  5  # # # # . # # # .
  6  . . . # . # . . .
  7  . # . # . # . # .
  8  . # . . . . . . .

- Arriba: (0, 2) -> valor 0 [libre] (ya visitada)
- Abajo: (2, 2) -> valor 0 [libre] (ya visitada)
- Izquierda: (1, 1) -> valor 1 [muro]
- Derecha: (1, 3) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Abajo | (2, 2) | valor: 0 | adyacente: sí`

## Ejemplo 2363 — laberinto semilla 100181, tipo `desvio`

Posición (6, 4), meta (3, 6), distancia BFS 7

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # # # # # . # .
  2  . . . . . . . # .
  3  . # # # . # M # .
  4  . . . # . # . . .
  5  # # . # . # # # .
  6  . . . # P # . . .
  7  . # # # v # . # .
  8  . . v v v . . # .

- Arriba: (5, 4) -> valor 0 [libre]
- Abajo: (7, 4) -> valor 0 [libre] (ya visitada)
- Izquierda: (6, 3) -> valor 1 [muro]
- Derecha: (6, 5) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (5, 4) | valor: 0 | adyacente: sí`

## Ejemplo 2387 — laberinto semilla 100015, tipo `ruta_optima`

Posición (7, 6), meta (4, 7), distancia BFS 4

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # . # # # # # .
  2  . # . . . . . . .
  3  . # # # . # . # #
  4  . . . # . # . M .
  5  # # . # . # . # .
  6  . . . # . # . . .
  7  . # # # . # P # .
  8  . . v v v v v # .

- Arriba: (6, 6) -> valor 0 [libre]
- Abajo: (8, 6) -> valor 0 [libre] (ya visitada)
- Izquierda: (7, 5) -> valor 1 [muro]
- Derecha: (7, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (6, 6) | valor: 0 | adyacente: sí`

## Ejemplo 2398 — laberinto semilla 100239, tipo `ruta_optima`

Posición (3, 0), meta (6, 0), distancia BFS 3

```
     0 1 2 3 4 5 6 7 8
  0  v v v v v v v # .
  1  v # # # # # v # .
  2  v . . . . # v v .
  3  P # # # . # # # .
  4  . . . . . . . # .
  5  . # # # . # . # .
  6  M # . . . # . . .
  7  . # . # # # # # .
  8  . # . . . . . . .

- Arriba: (2, 0) -> valor 0 [libre] (ya visitada)
- Abajo: (4, 0) -> valor 0 [libre]
- Izquierda: fuera del mapa
- Derecha: (3, 1) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo | Elijo: Abajo | (4, 0) | valor: 0 | adyacente: sí`

## Ejemplo 2569 — laberinto semilla 100231, tipo `desvio`

Posición (2, 4), meta (2, 5), distancia BFS 1

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . . .
  1  v # # # # # # # .
  2  v v v v P M . # .
  3  v # # # # # . # .
  4  v v v v v # . # .
  5  v # . # v # . # .
  6  . # . . . # . # .
  7  . # . # . # . # .
  8  . . . # . . . . .

- Arriba: (1, 4) -> valor 1 [muro]
- Abajo: (3, 4) -> valor 1 [muro]
- Izquierda: (2, 3) -> valor 0 [libre] (ya visitada)
- Derecha: (2, 5) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Derecha | (2, 5) | valor: 0 | adyacente: sí`

## Ejemplo 2583 — laberinto semilla 100231, tipo `ruta_optima`

Posición (7, 4), meta (7, 0), distancia BFS 8

```
     0 1 2 3 4 5 6 7 8
  0  . # . . . . . v v
  1  . # # # # # # # v
  2  . . . . . . . # v
  3  . # # # # # . # v
  4  . . . . . # . # v
  5  . # . # . # . # v
  6  . # . . . # . # v
  7  M # . # P # . # v
  8  . . . # v v v v v

- Arriba: (6, 4) -> valor 0 [libre]
- Abajo: (8, 4) -> valor 0 [libre] (ya visitada)
- Izquierda: (7, 3) -> valor 1 [muro]
- Derecha: (7, 5) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Izquierda | Elijo: Arriba | (6, 4) | valor: 0 | adyacente: sí`

## Ejemplo 2666 — laberinto semilla 100092, tipo `desvio`

Posición (6, 8), meta (6, 0), distancia BFS 16

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . . . . .
  1  # # . # . # . # .
  2  . # . # . # . . .
  3  . # . # . # . # .
  4  . # . # . # . v v
  5  . # . # # # # # v
  6  M . . # . . . # P
  7  . # . # . # . # v
  8  . . . . . # . . .

- Arriba: (5, 8) -> valor 0 [libre] (ya visitada)
- Abajo: (7, 8) -> valor 0 [libre] (ya visitada)
- Izquierda: (6, 7) -> valor 1 [muro]
- Derecha: fuera del mapa
```

**Respuesta (etiqueta):** `Meta hacia: Izquierda | Elijo: Abajo | (7, 8) | valor: 0 | adyacente: sí`

## Ejemplo 3363 — laberinto semilla 100210, tipo `reintento`

Posición (2, 6), meta (2, 1), distancia BFS 11

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . v v v
  1  . # # # # # v # v
  2  . M . . . # P # v
  3  # # # # . # v # #
  4  . . . # . # v . .
  5  . # # # . # # # .
  6  . . . # . . . # .
  7  . # . # . # . # .
  8  . . . . . . . . .

- Arriba: (1, 6) -> valor 0 [libre] (ya visitada)
- Abajo: (3, 6) -> valor 0 [libre] (ya visitada)
- Izquierda: (2, 5) -> valor 1 [muro]
- Derecha: (2, 7) -> valor 1 [muro]
```
Corrección recibida: Izquierda (2, 5) es un muro (valor 1). Celdas libres: Arriba (1, 6), Abajo (3, 6).

**Respuesta (etiqueta):** `Meta hacia: Izquierda | Elijo: Arriba | (1, 6) | valor: 0 | adyacente: sí`

## Ejemplo 3386 — laberinto semilla 100054, tipo `ruta_optima`

Posición (2, 0), meta (2, 2), distancia BFS 2

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # . # # # # # .
  2  P . M # . . . . .
  3  v # # # . # # # #
  4  v v v # . . . . .
  5  # # v # . # # # .
  6  . . . . . . . # .
  7  . # # # . # # # .
  8  . . . . . . . . .

- Arriba: (1, 0) -> valor 1 [muro]
- Abajo: (3, 0) -> valor 0 [libre] (ya visitada)
- Izquierda: fuera del mapa
- Derecha: (2, 1) -> valor 0 [libre]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Derecha | (2, 1) | valor: 0 | adyacente: sí`

## Ejemplo 3516 — laberinto semilla 100035, tipo `desvio`

Posición (4, 0), meta (8, 7), distancia BFS 11

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # # # . # . # .
  2  . # . . . # . . .
  3  v # . # # # # # .
  4  P # . # . . . # .
  5  . # . # . # . # .
  6  . # . . . . . # .
  7  . # # # # # . # .
  8  . . . . . . . M .

- Arriba: (3, 0) -> valor 0 [libre] (ya visitada)
- Abajo: (5, 0) -> valor 0 [libre]
- Izquierda: fuera del mapa
- Derecha: (4, 1) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Abajo y Derecha | Elijo: Abajo | (5, 0) | valor: 0 | adyacente: sí`

## Ejemplo 3726 — laberinto semilla 100225, tipo `ruta_optima`

Posición (6, 2), meta (0, 7), distancia BFS 15

```
     0 1 2 3 4 5 6 7 8
  0  . . . # . . . M .
  1  # # . # . # # # #
  2  . . . . . . . . .
  3  . # # # # # # # .
  4  . . . . . . . . .
  5  . # . # # # # # .
  6  . . P # . . . . .
  7  # # # # . # . # .
  8  . . . . . # . . .

- Arriba: (5, 2) -> valor 0 [libre]
- Abajo: (7, 2) -> valor 1 [muro]
- Izquierda: (6, 1) -> valor 0 [libre]
- Derecha: (6, 3) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (5, 2) | valor: 0 | adyacente: sí`

## Ejemplo 3880 — laberinto semilla 100185, tipo `ruta_optima`

Posición (8, 2), meta (6, 4), distancia BFS 4

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # # # . # # # .
  2  . . . # . . . . .
  3  . # # # . # . # #
  4  . . . . . . . . .
  5  . # . # # # # # .
  6  . # . . M # . . .
  7  . # . # # # . # #
  8  . # P v v v v v v

- Arriba: (7, 2) -> valor 0 [libre]
- Abajo: fuera del mapa
- Izquierda: (8, 1) -> valor 1 [muro]
- Derecha: (8, 3) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba y Derecha | Elijo: Arriba | (7, 2) | valor: 0 | adyacente: sí`

## Ejemplo 3881 — laberinto semilla 100074, tipo `ruta_optima`

Posición (3, 6), meta (3, 8), distancia BFS 12

```
     0 1 2 3 4 5 6 7 8
  0  . . . . . . . . .
  1  # # . # . # # # .
  2  . # . . . . . # .
  3  . # # # # # P # M
  4  . . . . . v v # .
  5  . # . # # # . # .
  6  . # . . . . . # .
  7  . # # # # # # # .
  8  . . . . . . . . .

- Arriba: (2, 6) -> valor 0 [libre]
- Abajo: (4, 6) -> valor 0 [libre] (ya visitada)
- Izquierda: (3, 5) -> valor 1 [muro]
- Derecha: (3, 7) -> valor 1 [muro]
```

**Respuesta (etiqueta):** `Meta hacia: Derecha | Elijo: Arriba | (2, 6) | valor: 0 | adyacente: sí`

## Ejemplo 3882 — laberinto semilla 100225, tipo `desvio`

Posición (0, 1), meta (3, 8), distancia BFS 10

```
     0 1 2 3 4 5 6 7 8
  0  v P v # . . . . .
  1  # # v # . # # # #
  2  v v v . . . . . .
  3  v # # # # # # # M
  4  v v v . . . . . .
  5  v # v # # # # # .
  6  v v v # . . . . .
  7  # # # # . # . # .
  8  . . . . . # . . .

- Arriba: fuera del mapa
- Abajo: (1, 1) -> valor 1 [muro]
- Izquierda: (0, 0) -> valor 0 [libre] (ya visitada)
- Derecha: (0, 2) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Abajo y Derecha | Elijo: Derecha | (0, 2) | valor: 0 | adyacente: sí`

## Ejemplo 3998 — laberinto semilla 100268, tipo `desvio`

Posición (2, 4), meta (0, 2), distancia BFS 4

```
     0 1 2 3 4 5 6 7 8
  0  . . M # . . v . .
  1  # # . # # # v # .
  2  . # . . P v v v v
  3  . # # # . # # # .
  4  . . . . . . . # .
  5  . # # # # # . # .
  6  . # . . . . . # .
  7  . # # # . # . # .
  8  . . . . . # . . .

- Arriba: (1, 4) -> valor 1 [muro]
- Abajo: (3, 4) -> valor 0 [libre]
- Izquierda: (2, 3) -> valor 0 [libre]
- Derecha: (2, 5) -> valor 0 [libre] (ya visitada)
```

**Respuesta (etiqueta):** `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (2, 3) | valor: 0 | adyacente: sí`
