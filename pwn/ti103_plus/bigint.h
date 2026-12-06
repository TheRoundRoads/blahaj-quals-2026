#ifndef BIGINT_H
#define BIGINT_H

#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <stdbool.h>

typedef struct Bigint {
	size_t size;
	uint8_t digits[];
} Bigint;

Bigint* create_bigint(size_t size);
Bigint* add_bigint(Bigint* a, Bigint* b);

#endif
