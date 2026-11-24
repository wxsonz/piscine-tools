#include "rush.h"

int	s_len(char *s)
{
	int	i;

	i = 0;
	while (s[i])
		i++;
	return (i);
}

int	s_same(char *a, char *b)
{
	int	i;

	i = 0;
	while (a[i] && a[i] == b[i])
		i++;
	return (a[i] == b[i]);
}

char	*s_cut(char *s, int len)
{
	char	*new;
	int		i;

	new = malloc(len + 1);
	if (new == NULL)
		return (NULL);
	i = 0;
	while (i < len)
	{
		new[i] = s[i];
		i++;
	}
	new[i] = '\0';
	return (new);
}

char	*s_join(char *a, char *b)
{
	char	*new;
	int		i;
	int		j;

	new = malloc(s_len(a) + s_len(b) + 1);
	if (new == NULL)
		return (NULL);
	i = 0;
	j = 0;
	while (a[j])
		new[i++] = a[j++];
	j = 0;
	while (b[j])
		new[i++] = b[j++];
	new[i] = '\0';
	return (new);
}

int	s_line(char *s)
{
	int	i;

	i = 0;
	while (s[i] && s[i] != '\n')
		i++;
	return (i);
}
