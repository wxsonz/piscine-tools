#include "rush.h"

int	o_word(t_out *out, char *word)
{
	char	*spaced;
	char	*old;

	old = out->all;
	if (old == NULL)
		out->all = s_cut(word, s_len(word));
	else
	{
		spaced = s_join(old, " ");
		if (spaced == NULL)
			return (0);
		out->all = s_join(spaced, word);
		free(spaced);
		free(old);
	}
	out->count++;
	return (out->all != NULL);
}

int	o_end(t_out *out, int ok)
{
	if (ok)
	{
		write(1, out->all, s_len(out->all));
		write(1, "\n", 1);
		free(out->all);
		return (0);
	}
	free(out->all);
	return (o_error("Dict Error\n"));
}

int	o_error(char *text)
{
	write(1, text, s_len(text));
	return (1);
}
