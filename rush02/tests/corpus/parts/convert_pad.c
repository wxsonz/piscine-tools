#include "rush.h"

static char	*n_fill(char *nb)
{
	char	*full;
	int		zeros;
	int		i;

	zeros = (3 - s_len(nb) % 3) % 3;
	full = malloc(s_len(nb) + zeros + 1);
	if (full == NULL)
		return (NULL);
	i = 0;
	while (i < zeros)
	{
		full[i] = '0';
		i++;
	}
	while (*nb)
		full[i++] = *nb++;
	full[i] = '\0';
	return (full);
}

int	n_say(t_dict *d, t_out *out, char *nb)
{
	char	*full;
	int		i;
	int		ok;

	while (nb[0] == '0' && nb[1])
		nb++;
	if (s_same(nb, "0"))
		return (n_key(d, out, "0"));
	full = n_fill(nb);
	ok = (full != NULL);
	i = 0;
	while (ok && full[i])
	{
		if (full[i] != '0' || full[i + 1] != '0' || full[i + 2] != '0')
			ok = n_three(d, out, full + i)
				&& n_scale(d, out, s_len(full) - i - 3);
		i += 3;
	}
	free(full);
	return (ok);
}
