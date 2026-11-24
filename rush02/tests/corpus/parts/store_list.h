typedef struct s_node
{
	char			*key;
	char			*word;
	struct s_node	*next;
}	t_node;

typedef struct s_dict
{
	t_node	*first;
}	t_dict;

