#include "rush.h"

char	*d_word(t_dict *d, char *key)
{
	t_node	*node;

	node = d->first;
	while (node)
	{
		if (s_same(node->key, key))
			return (node->word);
		node = node->next;
	}
	return (NULL);
}

void	d_clear(t_dict *d)
{
	t_node	*node;
	t_node	*next;

	node = d->first;
	while (node)
	{
		next = node->next;
		free(node->key);
		free(node->word);
		free(node);
		node = next;
	}
}
