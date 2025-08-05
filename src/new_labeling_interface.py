import json

with open('ru_ecomm_tree_category.json', 'r', encoding='utf-8') as file:
    # Загружаем данные из файла
    json_data = json.load(file)

def get_leaf_paths(data, current_path=[]):
    """Extract all leaf category paths from the JSON."""
    leaves = []
    if isinstance(data, dict):
        for key, value in data.items():
            if value == [] or not value:  # Empty list or empty dict means it's a leaf
                leaves.append(current_path + [key])
            elif isinstance(value, dict):
                leaves.extend(get_leaf_paths(value, current_path + [key]))
            elif isinstance(value, list):
                for subcat in value:
                    leaves.append(current_path + [key, subcat])
    return leaves

# Get all leaf paths
leaf_paths = get_leaf_paths(json_data)

# Generate the <Choices> XML
choices_xml = '<Choices name="taxonomy" toName="url" choice="single">\n'
for path in leaf_paths:
    full_path = " > ".join(path)
    choices_xml += f'  <Choice value="{full_path}"/>\n'
choices_xml += '</Choices>'

# Define the full Labeling Interface XML
interface_xml = f"""
<View>
  <HyperText name="url" value="<a href='$url'>$url</a>"/>
  {choices_xml}
  <TextArea name="picture_url" toName="url" required="true" placeholder="Введите URL картинки"/>
  <TextArea name="product_text" toName="url" required="true" placeholder="Введите описание товара"/>
</View>
"""

# Output the XML (you can also save it to a file)
print(interface_xml)