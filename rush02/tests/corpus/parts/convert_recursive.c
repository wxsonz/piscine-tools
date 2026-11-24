#include "rush.h"

int	n_say(t_dict *d, t_out *out, char *nb)
{
	char	three[4];
	int		size;
	int		i;

	while (nb[0] == '0' && nb[1])
		nb++;
	if (s_same(nb, "0"))
		return (out->count > 0 || n_key(d, out, "0"));
	size = (s_len(nb) - 1) % 3 + 1;
	i = 0;
	while (i < 3)
	{
		three[i] = '0';
		if (i >= 3 - size)
			three[i] = nb[i - 3 + size];
		i++;
	}
	three[3] = '\0';
	if (!n_three(d, out, three) || !n_scale(d, out, s_len(nb) - size))
		return (0);
	if (nb[size] == '\0')
		return (1);
	return (n_say(d, out, nb + size));
}
