#include "rush.h"

static int	n_digit(t_dict *d, t_out *out, char *nb, int left)
{
	char	key[3];

	key[0] = nb[0];
	key[1] = '\0';
	key[2] = '\0';
	if (left % 3 == 2 && nb[0] != '0')
		return (n_key(d, out, key) && n_key(d, out, "100"));
	if (left % 3 == 1 && nb[0] > '1')
	{
		key[1] = '0';
		return (n_key(d, out, key));
	}
	if (left % 3 == 1 && nb[0] == '1')
	{
		key[1] = nb[1];
		return (n_key(d, out, key));
	}
	return (1);
}

static int	n_ones(t_dict *d, t_out *out, char *nb, int left)
{
	char	key[2];
	int		said;

	said = (nb[0] != '0' || nb[1] != '0' || nb[2] != '0');
	key[0] = nb[2];
	key[1] = '\0';
	if (nb[2] != '0' && nb[1] != '1' && !n_key(d, out, key))
		return (0);
	return (!said || n_scale(d, out, left));
}

static int	n_walk(t_dict *d, t_out *out, char *nb, int len)
{
	char	last[3];
	int		i;
	int		ok;

	i = 0;
	ok = 1;
	last[0] = '0';
	last[1] = '0';
	while (ok && i < len)
	{
		last[2] = nb[i];
		if ((len - 1 - i) % 3 == 0)
			ok = n_ones(d, out, last, len - 1 - i);
		else
			ok = n_digit(d, out, nb + i, len - 1 - i);
		last[0] = last[1];
		last[1] = last[2];
		if ((len - 1 - i) % 3 == 0)
			last[1] = '0';
		if ((len - 1 - i) % 3 == 0)
			last[0] = '0';
		i++;
	}
	return (ok);
}

int	n_say(t_dict *d, t_out *out, char *nb)
{
	while (nb[0] == '0' && nb[1])
		nb++;
	if (s_same(nb, "0"))
		return (n_key(d, out, "0"));
	return (n_walk(d, out, nb, s_len(nb)));
}
