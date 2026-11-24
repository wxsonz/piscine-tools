#include "rush.h"

@LINE@

static int	d_count(char *text)
{
	int	n;

	n = 1;
	while (*text)
	{
		if (*text == '\n')
			n++;
		text++;
	}
	return (n);
}

static int	d_put(t_dict *d, char *line, int start)
{
	int	k;
	int	len;

	k = 0;
	while (line[k] >= '0' && line[k] <= '9')
		k++;
	len = s_line(line);
	while (len > start && line[len - 1] == ' ')
		len--;
	d->all[d->size].key = s_cut(line, k);
	d->all[d->size].word = s_cut(line + start, len - start);
	d->size++;
	return (d->all[d->size - 1].key && d->all[d->size - 1].word);
}

int	d_fill(t_dict *d, char *text)
{
	int	start;

	d->size = 0;
	d->all = malloc(sizeof(t_entry) * d_count(text));
	while (d->all && *text)
	{
		if (*text != '\n')
		{
			start = d_line(text);
			if (start < 0 || !d_put(d, text, start))
				return (0);
		}
		text += s_line(text);
		if (*text == '\n')
			text++;
	}
	return (d->all != NULL);
}
