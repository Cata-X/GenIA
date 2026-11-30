# Muestra para revisión manual del dataset del Navegante

50 ejemplos elegidos al azar (semilla fija) de `train.jsonl`. Para cada uno, revisar a mano
en el dibujo que el movimiento elegido (1) va a una celda libre, (2) tiene la coordenada correcta y
(3) es un paso de una ruta más corta hacia la meta. Marcar [x] si es correcto y anotar cualquier error.
P = posición actual, M = meta, # = muro, . = libre. Filas hacia abajo, columnas hacia la derecha.

Revisado por: ____________________   Fecha: __________   Correctos: ___ / 50

## train-00443  (semilla 100331, paso 49, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # # # . # .
2  . . . . . . . . .
3  # # # # # # # # .
4  . . . # P . . . .
5  . # . # . # # # #
6  . # . # . # . . .
7  . # . # . # . # M
8  . # . . . . . . .
```

- Posición (4, 4) → meta (7, 8), distancia BFS 9
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Abajo | (5, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03797  (semilla 100165, paso 27, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . # . . .
1  # # # # . # . # .
2  . . . # . # . . .
3  # # . # . # . # .
4  . . . # . . . # .
5  . # # # # # . # .
6  . . . . . # . . .
7  . # . # . # # # P
8  . M . # . . . . .
```

- Posición (7, 8) → meta (8, 1), distancia BFS 12
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (8, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01900  (semilla 100394, paso 41, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . # . . . . .
1  # # . # # # . # .
2  . . . . . . . # .
3  . # # # # # # # .
4  M . . . . . . # .
5  # # . # # # # # .
6  . . P # . . . . .
7  . # . # . # . # #
8  . . . . . . . . .
```

- Posición (6, 2) → meta (4, 0), distancia BFS 4
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (5, 2) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00325  (semilla 100182, paso 1, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # M . . . . . .
1  . # . # # # # # .
2  . . . # . . . . .
3  # # . # . # # # .
4  . # . . . # P . .
5  . # . # # # . # .
6  . . . # . . . # .
7  . # # # # # . # .
8  . . . . . . . . .
```

- Posición (4, 6) → meta (0, 2), distancia BFS 12
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Derecha | (4, 7) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00055  (semilla 100334, paso 6, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . # .
1  . # . # . # . # .
2  . # . # . . . # .
3  . # . # . # # # .
4  . . . # . # . . .
5  . # # # . # . # M
6  . # . . . # . # .
7  . # . # # # . # .
8  . . P . . . . . .
```

- Posición (8, 2) → meta (5, 8), distancia BFS 9
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Derecha | (8, 3) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02683  (semilla 100326, paso 28, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . M . . . .
1  . # # # . # # # #
2  . . . # . . P . .
3  # # . # # # . # .
4  . # . . . . . . .
5  . # # # . # . # .
6  . . . . . # . # .
7  . # . # # # . # .
8  . # . . . . . . .
```

- Posición (2, 6) → meta (0, 4), distancia BFS 4
- Movimientos óptimos: Izquierda
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (2, 5) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01320  (semilla 100349, paso 14, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . # . . .
1  # # # # . # . # .
2  . . . . . # . # .
3  . # . # # # # # .
4  . . . P . . M . .
5  . # . # . # # # .
6  . # . . . # . . .
7  . # # # . # . # #
8  . . . . . # . . .
```

- Posición (4, 3) → meta (4, 6), distancia BFS 3
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Derecha | Elijo: Derecha | (4, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03246  (semilla 100327, paso 9, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . M . # . . .
1  . # # # . # . # .
2  . . . # . . . # .
3  # # . # # # P # .
4  . # . . . # . . .
5  . # # # . # . # .
6  . . . . . . . # .
7  . # # # # # . # .
8  . . . . . . . . .
```

- Posición (3, 6) → meta (0, 3), distancia BFS 6
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (2, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01663  (semilla 100075, paso 19, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . # . . . . .
1  . # . # . # . # #
2  . # . . . # . . .
3  . # . # # # . # .
4  . . . . . # . # .
5  # # # # . # . # .
6  . . . # . . . . P
7  . # . # # # # # .
8  . . . . . M . . .
```

- Posición (6, 8) → meta (8, 5), distancia BFS 5
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (7, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02562  (semilla 100342, paso 15, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . . M . . . .
1  # # # # # # # # .
2  . . . . . # . . P
3  . # . # # # . # #
4  . # . . . . . # .
5  . # . # . # # # .
6  . . . # . . . . .
7  # # . # . # # # .
8  . . . . . . . . .
```

- Posición (2, 8) → meta (0, 4), distancia BFS 6
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (1, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03704  (semilla 100228, paso 23, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # . # . # #
2  . # . # . . . . .
3  . # . # # # # # .
4  . # . # . . . . .
5  . # # # . # # # .
6  . . . . . . . # .
7  # # . # . # . # M
8  . . . . P # . . .
```

- Posición (8, 4) → meta (7, 8), distancia BFS 9
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Arriba | (7, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03300  (semilla 100093, paso 18, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # # # . # .
2  . # . # . # . # M
3  . # . # . # . # P
4  . # . # . # . # .
5  . # . # . # . # .
6  . # . . . . . . .
7  . # # # # # . # .
8  . . . . . . . . .
```

- Posición (3, 8) → meta (2, 8), distancia BFS 1
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba | Elijo: Arriba | (2, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00751  (semilla 100005, paso 1, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . P . . . # . . .
1  # # . # . # . # .
2  . . . . . # . # .
3  . # # # # # # # M
4  . # . . . . . . .
5  . # . # . # # # .
6  . . . # . . . . .
7  . # # # . # . # #
8  . . . . . # . . .
```

- Posición (0, 1) → meta (3, 8), distancia BFS 20
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Derecha | (0, 2) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01633  (semilla 100176, paso 69, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . M . .
1  . # . # . # # # .
2  . # . # . # . . .
3  . # . # P # . # .
4  . # . . . # . . .
5  . # # # . # . # #
6  . . . . . # . . .
7  # # . # # # # # .
8  . . . . . . . . .
```

- Posición (3, 4) → meta (0, 6), distancia BFS 5
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Arriba | (2, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00737  (semilla 100073, paso 7, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . . M # . . .
1  . # . # . # . # .
2  . . . # . # . . .
3  # # # # . # . # .
4  . . . . P # . # .
5  . # # # # # . # .
6  . # . . . . . # .
7  . # # # . # # # .
8  . . . . . . . . .
```

- Posición (4, 4) → meta (0, 4), distancia BFS 4
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba | Elijo: Arriba | (3, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01424  (semilla 100256, paso 1, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . # . . .
1  . # # # . # . # #
2  . . . # . # . . P
3  . # M # . # # # .
4  . # . # . . . . .
5  . # # # # # # # .
6  . . . . . . . # .
7  . # . # . # # # .
8  . . . . . . . . .
```

- Posición (2, 8) → meta (3, 2), distancia BFS 19
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (3, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02438  (semilla 100283, paso 12, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . # . . .
1  # # . # . # . # .
2  . . . # . . . # .
3  . # . # # # . # .
4  . # . . . . . # .
5  . # # # # # . # .
6  . . . . . # . . .
7  # # # # . # P # #
8  . M . . . . . . .
```

- Posición (7, 6) → meta (8, 1), distancia BFS 6
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (8, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00733  (semilla 100115, paso 6, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . # . . . # .
1  # # . # . # . # .
2  . . . . P # . # .
3  . # # # . # . # .
4  . . . . . # . . .
5  . # . # # # # # .
6  . . . # . . . . .
7  # # . # . # # # #
8  M . . . . . . . .
```

- Posición (2, 4) → meta (8, 0), distancia BFS 10
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (3, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01133  (semilla 100009, paso 14, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # . # . # #
2  . # M # . # . . .
3  . # . # . # . # .
4  . . P # . . . # .
5  # # . # . # # # .
6  . # . . . . . # .
7  . # # # # # . # .
8  . . . . . . . . .
```

- Posición (4, 2) → meta (2, 2), distancia BFS 2
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba | Elijo: Arriba | (3, 2) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01183  (semilla 100061, paso 17, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # # # . # .
2  . # . . . # P . .
3  M # # # # # . # .
4  . . . # . . . # .
5  . # . # . # # # #
6  . . . . . . . . .
7  . # # # # # # # .
8  . . . . . . . . .
```

- Posición (2, 6) → meta (3, 0), distancia BFS 13
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (3, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02813  (semilla 100390, paso 11, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . # . . .
1  . # . # . # . # #
2  M . . # . . . . .
3  . # # # . # # # .
4  . . . . . # . . .
5  P # # # # # . # .
6  . . . # . . . # .
7  # # . # . # . # .
8  . . . . . . . # .
```

- Posición (5, 0) → meta (2, 0), distancia BFS 3
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba | Elijo: Arriba | (4, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02497  (semilla 100310, paso 2, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . P . . . . # .
1  . # . # # # . # .
2  . . . # M # . # .
3  # # # # . # . # .
4  . . . . . # . # .
5  # # . # . # . # .
6  . . . . . . . # .
7  . # # # # # . # .
8  . . . . . . . . .
```

- Posición (0, 2) → meta (2, 4), distancia BFS 16
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Derecha | (0, 3) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00313  (semilla 100075, paso 11, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . # . # . . . . .
1  . # . # . # . # #
2  . # . . . # . . .
3  . # . # # # . # .
4  . . . . . # . # .
5  # # # # . # . # .
6  . . . # . . P . .
7  . # . # # # # # .
8  . . . . . M . . .
```

- Posición (6, 6) → meta (8, 5), distancia BFS 7
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Derecha | (6, 7) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02619  (semilla 100059, paso 7, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . # . P . # . . M
1  . # . # . # # # .
2  . # . # . . . . .
3  . # . # # # . # .
4  . . . . . # . # .
5  . # . # . # . # .
6  . . . . . # . . .
7  # # # # # # # # .
8  . . . . . . . . .
```

- Posición (0, 3) → meta (0, 8), distancia BFS 9
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Derecha | Elijo: Derecha | (0, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02704  (semilla 100389, paso 25, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . # . . .
1  . # . # # # . # .
2  . # . . . . . . .
3  M # # # # # # # .
4  . P . . . . . . .
5  # # # # # # . # .
6  . . . . . . . # .
7  . # . # # # . # .
8  . . . . . # . . .
```

- Posición (4, 1) → meta (3, 0), distancia BFS 2
- Movimientos óptimos: Izquierda
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (4, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01399  (semilla 100066, paso 3, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # # # # # . # .
2  P . . # . . . . .
3  # # . # . # # # .
4  . . . . . . . . .
5  . # # # # # . # M
6  . # . . . . . # .
7  . # # # . # # # .
8  . . . . . # . . .
```

- Posición (2, 0) → meta (5, 8), distancia BFS 11
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Derecha | (2, 1) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01237  (semilla 100084, paso 12, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # # # . # #
2  . . . . . # . . M
3  . # # # # # # # .
4  . . . . . . . # .
5  . # # # # # . # .
6  . . . . . # . . .
7  . # # # . # # # .
8  . . . . . . P . .
```

- Posición (8, 6) → meta (2, 8), distancia BFS 8
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Derecha | (8, 7) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00273  (semilla 100399, paso 6, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # P . . . . . .
1  M # . # . # # # .
2  . # . # . . . # .
3  . # . # # # . # .
4  . # . . . # . # .
5  . # # # . # . # .
6  . . . . . # . # .
7  . # . # # # . # .
8  . . . . . . . . .
```

- Posición (0, 2) → meta (1, 0), distancia BFS 17
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Abajo | (1, 2) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01043  (semilla 100051, paso 21, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . # . . . . .
1  . # . # . # . # .
2  . . . # . # . . .
3  . # . # . # . # .
4  . # . . . # . # .
5  . # . # # # . # .
6  . # . P . . . # .
7  . # . # # # # # .
8  M . . # . . . . .
```

- Posición (6, 3) → meta (8, 0), distancia BFS 5
- Movimientos óptimos: Izquierda
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Izquierda | (6, 2) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03889  (semilla 100340, paso 19, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # . # # # .
2  . # . . . # . . M
3  . # # # . # . # #
4  . . . . . # . . .
5  # # . # . # P # .
6  . . . # . . . # .
7  . # # # # # # # .
8  . . . . . . . . .
```

- Posición (5, 6) → meta (2, 8), distancia BFS 5
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Arriba | (4, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03077  (semilla 100212, paso 1, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  P . . . . . . . .
1  # # . # # # # # .
2  . # . . . . . # M
3  . # # # # # . # .
4  . . . . . # . # .
5  . # . # . # . # .
6  . # . . . # . . .
7  . # . # # # # # .
8  . . . . . . . . .
```

- Posición (0, 0) → meta (2, 8), distancia BFS 10
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Derecha | (0, 1) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03387  (semilla 100393, paso 7, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . M
1  P # . # # # # # #
2  . # . # . . . . .
3  . # . # . # # # .
4  . # . . . . . # .
5  . # . # . # # # .
6  . . . . . . . # .
7  . # . # # # . # .
8  . . . # . . . . .
```

- Posición (1, 0) → meta (0, 8), distancia BFS 19
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Abajo | (2, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03834  (semilla 100329, paso 21, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . # . . .
1  . # . # . # . # .
2  . . . # . # . # .
3  . # # # . # . # .
4  . . . . . # P # .
5  . # # # . # . # .
6  . . . . . . . . .
7  # # # # # # # # .
8  . . . . . . . . M
```

- Posición (4, 6) → meta (8, 8), distancia BFS 6
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Abajo | (5, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02678  (semilla 100026, paso 13, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . . . . .
1  . # # # # # # # .
2  . . . . . . . # .
3  . # # # . # # # .
4  . . . . . # . . .
5  P # # # . # . # #
6  M . . # . . . . .
7  # # . # . # # # .
8  . . . # . . . . .
```

- Posición (5, 0) → meta (6, 0), distancia BFS 1
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo | Elijo: Abajo | (6, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03512  (semilla 100088, paso 6, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . # . . . . .
1  # # . # . # # # .
2  . # . P . # . . .
3  M # # # # # . # .
4  . . . # . . . . .
5  . # . # . # # # #
6  . . . . . . . . .
7  . # # # # # # # .
8  . . . . . . . . .
```

- Posición (2, 3) → meta (3, 0), distancia BFS 24
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Derecha | (2, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01044  (semilla 100244, paso 5, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . . . # . . . . .
1  # # . # # # . # .
2  . # . . . . . # .
3  . # . # . # # # .
4  P # . . . # . # .
5  . # # # M # . # .
6  . . . # . . . # .
7  . # . # . # . # .
8  . . . . . # . . .
```

- Posición (4, 0) → meta (5, 4), distancia BFS 11
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Abajo | (5, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01741  (semilla 100209, paso 19, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . M . . .
1  . # # # . # # # .
2  . # . . . . . # .
3  . # . # # # P # .
4  . . . # . . . # .
5  # # . # . # . # .
6  . # . . . # . # .
7  . # . # # # . # .
8  . . . . . # . . .
```

- Posición (3, 6) → meta (0, 5), distancia BFS 6
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (2, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-02072  (semilla 100088, paso 16, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . . . # . . . P .
1  # # . # . # # # .
2  . # . . . # . . .
3  M # # # # # . # .
4  . . . # . . . . .
5  . # . # . # # # #
6  . . . . . . . . .
7  . # # # # # # # .
8  . . . . . . . . .
```

- Posición (0, 7) → meta (3, 0), distancia BFS 18
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo e Izquierda | Elijo: Derecha | (0, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00935  (semilla 100034, paso 48, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . # . . .
1  # # . # . # . # .
2  . . . . . # . # .
3  . # . # # # . # .
4  . . . . . . . # P
5  # # . # . # # # M
6  . # . # . . . # .
7  . # . # # # . # .
8  . . . . . . . # .
```

- Posición (4, 8) → meta (5, 8), distancia BFS 1
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo | Elijo: Abajo | (5, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00641  (semilla 100063, paso 65, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . # . . .
1  # # # # . # # # .
2  . . . # . . . . .
3  . # . # . # # # .
4  . # . # . . . . .
5  M # . # . # . # .
6  . . . # . # . . .
7  . # . # . # # # #
8  . # . . P . . . .
```

- Posición (8, 4) → meta (5, 0), distancia BFS 7
- Movimientos óptimos: Izquierda
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (8, 3) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03006  (semilla 100269, paso 9, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . P . . .
1  . # . # # # . # .
2  . . . # . # . # .
3  # # . # . # . # .
4  . . . # . . . # .
5  # # . # . # # # M
6  . . . # . . . # .
7  . # . # # # . # .
8  . . . . . . . . .
```

- Posición (0, 5) → meta (5, 8), distancia BFS 8
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Derecha | (0, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03597  (semilla 100101, paso 15, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . . . # .
1  # # # # # # . # .
2  . . . . . # M . .
3  . # # # . # # # .
4  . . . . . # . # P
5  . # . # . # . # .
6  . . . # . . . . .
7  . # # # # # # # .
8  . . . . . . . . .
```

- Posición (4, 8) → meta (2, 6), distancia BFS 4
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Arriba | (3, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01382  (semilla 100190, paso 12, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # # # # # .
2  . # . # . . . . .
3  . # # # . # . # .
4  . . . P . # . # .
5  # # # # # # . # .
6  . . . . . . . . .
7  . # # # . # . # #
8  . . . . . M . . .
```

- Posición (4, 3) → meta (8, 5), distancia BFS 12
- Movimientos óptimos: Derecha
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Derecha | (4, 4) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03450  (semilla 100127, paso 9, eps 0.3)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . . . . .
1  . # # # . # # # .
2  . . . . . # . . .
3  . # # # . # . # #
4  . . M # . . . # .
5  # # . # . # # # .
6  . . . # . # . . .
7  . # # # . # # # .
8  . . . . P . . . .
```

- Posición (8, 4) → meta (4, 2), distancia BFS 10
- Movimientos óptimos: Izquierda
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (8, 3) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01417  (semilla 100075, paso 4, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . # . # . . . . .
1  . # . # . # . # #
2  . # . . . # . . .
3  . # P # # # . # .
4  . . . . . # . # .
5  # # # # . # . # .
6  . . . # . . . . .
7  . # . # # # # # .
8  . . . . . M . . .
```

- Posición (3, 2) → meta (8, 5), distancia BFS 14
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Abajo | (4, 2) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-03859  (semilla 100307, paso 18, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . . . . M
1  # # . # . # # # .
2  . . . # . . . # .
3  . # # # # # # # .
4  P . . . . . . . .
5  # # # # . # . # .
6  . . . # . . . # .
7  . # . # . # . # .
8  . # . . . . . # .
```

- Posición (4, 0) → meta (0, 8), distancia BFS 12
- Movimientos óptimos: Arriba, Derecha
- Salida: `Meta hacia: Arriba y Derecha | Elijo: Arriba | (3, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-00898  (semilla 100269, paso 30, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . # . . . . . . .
1  . # . # # # . # .
2  . . . # . # P # .
3  # # . # . # . # .
4  . . . # . . . # .
5  # # . # . # # # M
6  . . . # . . . # .
7  . # . # # # . # .
8  . . . . . . . . .
```

- Posición (2, 6) → meta (5, 8), distancia BFS 9
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Abajo y Derecha | Elijo: Arriba | (1, 6) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01630  (semilla 100211, paso 45, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  M # . . . . . . .
1  . # # # # # . # .
2  . P . . . . . # .
3  # # . # . # # # .
4  . . . . . . . . .
5  . # . # # # # # #
6  . # . # . . . # .
7  . # . # . # . # .
8  . . . . . # . . .
```

- Posición (2, 1) → meta (0, 0), distancia BFS 3
- Movimientos óptimos: Izquierda
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Izquierda | (2, 0) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01858  (semilla 100111, paso 13, eps 0.0)

```
   0 1 2 3 4 5 6 7 8
0  . . . . . . . . .
1  # # # # . # . # .
2  . . . # . . . # .
3  . # . # . # . # .
4  . # . # . . . . .
5  M # # # # # # # .
6  . . . # . . . # P
7  . # . # . # . # .
8  . # . . . # . . .
```

- Posición (6, 8) → meta (5, 0), distancia BFS 17
- Movimientos óptimos: Abajo
- Salida: `Meta hacia: Arriba e Izquierda | Elijo: Abajo | (7, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 

## train-01562  (semilla 100119, paso 9, eps 0.6)

```
   0 1 2 3 4 5 6 7 8
0  . . . # . # . . .
1  # # . # . # . # .
2  . # . # M . . # P
3  . # . # # # # # .
4  . . . # . . . . .
5  . # . # . # # # .
6  . . . # . # . . .
7  . # . # . # . # #
8  . . . . . . . . .
```

- Posición (2, 8) → meta (2, 4), distancia BFS 8
- Movimientos óptimos: Arriba
- Salida: `Meta hacia: Izquierda | Elijo: Arriba | (1, 8) | valor: 0 | adyacente: sí`
- [ ] correcto    Observación: 
