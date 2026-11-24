#include "rush.h"

static void	n_copy(char *three, char *nb, int size)
{
	int	i;

	i = 0;
	three[0] = '0';
	three[1] = '0';
	three[2] = '0';
	three[3] = '\0';
	while (i < size)
	{
		three[3 - size + i] = nb[i];
		i++;
	}
}

int	n_say(t_dict *d, t_out *out, char *nb)
{
	char	three[4];
	int		size;

	while (nb[0] == '0' && nb[1])
		nb++;
	if (s_same(nb, "0"))
		return (n_key(d, out, "0"));
	size = s_len(nb) % 3;
	if (size == 0)
		size = 3;
	while (*nb)
	{
		n_copy(three, nb, size);
		nb += size;
		size = 3;
		if (!s_same(three, "000") && (!n_three(d, out, three)
				|| !n_scale(d, out, s_len(nb))))
			return (0);
	}
	return (1);
}
