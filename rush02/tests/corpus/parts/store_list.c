#include "rush.h"

@LINE@

static t_node	*d_node(char *line, int start, int len)
{
	t_node	*node;
	int		k;

	k = 0;
	while (line[k] >= '0' && line[k] <= '9')
		k++;
	while (len > start && line[len - 1] == ' ')
		len--;
	node = malloc(sizeof(t_node));
	if (node == NULL)
		return (NULL);
	node->key = s_cut(line, k);
	node->word = s_cut(line + start, len - start);
	if (node->key && node->word)
		return (node);
	free(node->key);
	free(node->word);
	free(node);
	return (NULL);
}

int	d_fill(t_dict *d, char *text)
{
	t_node	*node;
	int		start;

	d->first = NULL;
	while (*text)
	{
		if (*text != '\n')
		{
			start = d_line(text);
			if (start < 0)
				return (0);
			node = d_node(text, start, s_line(text));
			if (node == NULL)
				return (0);
			node->next = d->first;
			d->first = node;
		}
		text += s_line(text);
		if (*text == '\n')
			text++;
	}
	return (1);
}
