// SPDX-License-Identifier: GPL-3.0-only
#include "theme_pack.h"
#include <stdio.h>

int main(void) {
    for (size_t i = 0; i < theme_pack_count; i++) {
        const struct theme_pack *p = &theme_packs[i];
        for (size_t j = 0; j < p->count; j++) {
            const struct theme_asset *a = &p->assets[j];
            printf("%s\t%s\t%s\t%s\t%d\t%s\n", p->id, p->title, p->kind, a->key, a->split, a->path);
        }
    }
    return ferror(stdout) != 0;
}
