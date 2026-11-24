#include "rush.h"

int	main(int argc, char **argv)
{
	t_dict	dict;
	t_out	out;
	char	*path;
	char	*text;
	int		ok;

	if (argc < 2 || argc > 3 || !ft_check(argv[argc - 1]))
		return (o_error("Error\n"));
	path = "numbers.dict";
	if (argc == 3)
		path = argv[1];
	text = ft_load(path);
	if (text == NULL)
		return (o_error("Dict Error\n"));
	ok = d_fill(&dict, text);
	out.count = 0;
	out.all = NULL;
	if (ok)
		ok = n_say(&dict, &out, argv[argc - 1]);
	d_clear(&dict);
	free(text);
	return (o_end(&out, ok));
}
