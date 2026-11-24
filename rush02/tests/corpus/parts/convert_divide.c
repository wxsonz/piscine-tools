#include "rush.h"

static unsigned int	n_int(char *s)
{
	unsigned int	n;

	n = 0;
	while (*s)
	{
		n = n * 10 + (*s - '0');
		s++;
	}
	return (n);
}

static int	n_part(t_dict *d, t_out *out, unsigned int n, int zeros)
{
	char	three[4];

	three[0] = n / 100 + '0';
	three[1] = n / 10 % 10 + '0';
	three[2] = n % 10 + '0';
	three[3] = '\0';
	if (n == 0)
		return (1);
	return (n_three(d, out, three) && n_scale(d, out, zeros));
}

int	n_say(t_dict *d, t_out *out, char *nb)
{
	unsigned int	n;

	n = n_int(nb);
	if (n == 0)
		return (n_key(d, out, "0"));
	if (!n_part(d, out, n / 1000000000, 9))
		return (0);
	if (!n_part(d, out, n / 1000000 % 1000, 6))
		return (0);
	if (!n_part(d, out, n / 1000 % 1000, 3))
		return (0);
	return (n_part(d, out, n % 1000, 0));
}
