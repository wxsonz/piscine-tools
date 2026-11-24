#include "rush.h"

void	d_clear(t_dict *d)
{
	int	i;

	i = 0;
	while (i < 10)
	{
		free(d->ones[i]);
		free(d->teens[i]);
		free(d->tens[i]);
		i++;
	}
	i = 0;
	while (i < 43)
	{
		free(d->scale[i]);
		i++;
	}
}
