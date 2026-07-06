from rest_framework import serializers


class PSEACloseInputSerializer(serializers.Serializer):
    # La clôture PSEA impose un message neutre ; aucun contenu libre n'est requis,
    # mais on accepte une note interne facultative (non envoyée à l'auteur).
    note = serializers.CharField(required=False, allow_blank=True)


class PSEANoteInputSerializer(serializers.Serializer):
    note = serializers.CharField()


class PSEAReclassifyInputSerializer(serializers.Serializer):
    reason = serializers.CharField(required=False, allow_blank=True)
