def test_attach_command_channel(test_document_type):
    new_command_channel = "traktor_bowling"
    test_document_type.attach_command_channel(new_command_channel)
    assert test_document_type.command_channel.name == new_command_channel
