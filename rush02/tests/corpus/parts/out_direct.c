#include "rush.h"

int	o_word(t_out *out, char *word)
{
	if (out->count > 0)
		write(1, " ", 1);
	write(1, word, s_len(word));
	out->count++;
	return (1);
}

int	o_end(t_out *out, int ok)
{
	(void)out;
	if (ok)
	{
		write(1, "\n", 1);
		return (0);
	}
	return (o_error("Dict Error\n"));
}

int	o_error(char *text)
{
	write(1, text, s_len(text));
	return (1);
}
