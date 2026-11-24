#include "rush.h"

int	n_key(t_dict *d, t_out *out, char *key)
{
	char	*word;

	word = d_word(d, key);
	if (word == NULL)
		return (0);
	return (o_word(out, word));
}

int	n_three(t_dict *d, t_out *out, char *three)
{
	char	key[3];

	key[0] = three[0];
	key[1] = '\0';
	key[2] = '\0';
	if (three[0] != '0' && (!n_key(d, out, key) || !n_key(d, out, "100")))
		return (0);
	key[0] = three[1];
	key[1] = '0';
	if (three[1] == '1')
		key[1] = three[2];
	if (three[1] != '0' && !n_key(d, out, key))
		return (0);
	key[0] = three[2];
	key[1] = '\0';
	if (three[1] != '1' && three[2] != '0' && !n_key(d, out, key))
		return (0);
	return (1);
}

int	n_scale(t_dict *d, t_out *out, int zeros)
{
	char	*key;
	int		i;
	int		ok;

	if (zeros == 0)
		return (1);
	key = malloc(zeros + 2);
	if (key == NULL)
		return (0);
	key[0] = '1';
	i = 0;
	while (i < zeros)
	{
		i++;
		key[i] = '0';
	}
	key[i + 1] = '\0';
	ok = n_key(d, out, key);
	free(key);
	return (ok);
}
