#include "rush.h"

@LINE@

static char	**d_slot(t_dict *d, char *key, int len)
{
	int	i;

	if (len == 1)
		return (&d->ones[key[0] - '0']);
	if (len == 2 && key[0] == '1')
		return (&d->teens[key[1] - '0']);
	if (len == 2 && key[1] == '0')
		return (&d->tens[key[0] - '0']);
	i = 1;
	while (i < len && key[i] == '0')
		i++;
	if (key[0] != '1' || i != len || len > 43)
		return (NULL);
	return (&d->scale[len - 1]);
}

static int	d_put(t_dict *d, char *line, int start)
{
	char	**slot;
	int		k;
	int		len;

	k = 0;
	while (line[k] >= '0' && line[k] <= '9')
		k++;
	slot = d_slot(d, line, k);
	if (slot == NULL)
		return (1);
	len = s_line(line);
	while (len > start && line[len - 1] == ' ')
		len--;
	free(*slot);
	*slot = s_cut(line + start, len - start);
	return (*slot != NULL);
}

int	d_fill(t_dict *d, char *text)
{
	int	i;
	int	start;

	i = 0;
	while (i < (int) sizeof(t_dict))
		((char *)d)[i++] = 0;
	while (*text)
	{
		start = 0;
		if (*text != '\n')
			start = d_line(text);
		if (start < 0)
			return (0);
		if (start > 0 && !d_put(d, text, start))
			return (0);
		text += s_line(text);
		if (*text == '\n')
			text++;
	}
	return (1);
}

char	*d_word(t_dict *d, char *key)
{
	char	**slot;

	slot = d_slot(d, key, s_len(key));
	if (slot == NULL)
		return (NULL);
	return (*slot);
}
