#include "rush.h"

char	*d_word(t_dict *d, char *key)
{
	int	i;

	i = 0;
	while (i < d->size)
	{
		if (s_same(d->all[i].key, key))
			return (d->all[i].word);
		i++;
	}
	return (NULL);
}

void	d_clear(t_dict *d)
{
	int	i;

	i = 0;
	while (i < d->size)
	{
		free(d->all[i].key);
		free(d->all[i].word);
		i++;
	}
	free(d->all);
}
