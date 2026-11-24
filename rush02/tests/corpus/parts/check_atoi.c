#include "rush.h"

int	ft_check(char *s)
{
	unsigned int	n;
	int				i;

	i = 0;
	n = 0;
	while (s[i] >= '0' && s[i] <= '9')
	{
		n = n * 10 + (s[i] - '0');
		i++;
	}
	return (i > 0 && s[i] == '\0');
}
