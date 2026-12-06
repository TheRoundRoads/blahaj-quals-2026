#include "bigint.h"

Bigint* create_bigint(size_t size) {
	Bigint* obj = malloc(sizeof(Bigint) + size);
	if (!obj) return NULL;

	obj->size = size;

	return obj;
}

Bigint* add_bigint(Bigint* a, Bigint* b) {
	size_t max_size = a->size > b->size ? a->size : b->size;
	Bigint* new = create_bigint(max_size + 1);
	new->size = 0;

	if (new == NULL) {
		fprintf(stderr, "out of memory");
		exit(1);
	}

	uint16_t carry = 0;
	size_t idx = 0;

	for (; idx < max_size; idx++) {
		uint16_t sum = carry;

		if (idx < a->size)
			sum += a->digits[idx];
		if (idx < b->size)
			sum += b->digits[idx];

		new->digits[idx] = (uint8_t)(sum % 10);
		carry = sum / 10;
		new->size++;
	}

	for (; carry > 0; idx++) {
		new->digits[idx] = carry % 10;
		carry /= 10;
		new->size++;
	}

	free(a);
	free(b);

	return new;
}
