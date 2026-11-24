typedef struct s_entry
{
	char	*key;
	char	*word;
}	t_entry;

typedef struct s_dict
{
	t_entry	*all;
	int		size;
}	t_dict;

