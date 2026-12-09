"""``krova.sandbox``: bring a sandbox Cube up from a ``krova.yaml`` spec.

``sandbox_up``, ``sandbox_down`` and ``sandbox_status`` do the work, and ``Sandbox.create`` is the
minimal object form of the same thing. The spec format is the JSON Schema in
``krova/sandbox/krova-spec-v1.json``, the same file the Node SDK ships (``@krovacloud/sdk/sandbox``)
and krova.cloud publishes at ``SCHEMA_URL``.

Environment variables from the spec are written to the Cube over SSH. Secrets are read by name from
this machine and sent over SSH on standard input to a file only the Cube's login user can read
(mode 0600). They never go in ``userData``, the create request, labels, logs, error text, a
``repr`` or a traceback.

Example::

    import krova
    from krova.sandbox import Sandbox

    client = krova.Krova()
    sandbox = Sandbox.create(client, "krova.yaml", private_key=open("id_ed25519").read())
    print(sandbox.cube_id, sandbox.result.warnings)
    sandbox.down()
"""

from .builder import (
    BUILDER_ID_LABEL,
    BUILDER_LABEL,
    DEFAULT_MAX_TEMPLATE_AGE_DAYS,
    RESERVED_BUILDER_LABELS,
    SPEC_HASH_LABEL,
    builder_owner_id,
    is_owned_builder,
    owned_builder_hash,
)
from .dockerfile import (
    DockerfileError,
    DockerfileSetup,
    ParsedDockerfile,
    apply_dockerfile,
    dockerfile_to_setup,
    looks_like_secret_name,
    parse_dockerfile,
)
from .down import (
    DownAction,
    DownSkip,
    PortStatus,
    SandboxDownResult,
    SandboxStatusCube,
    SandboxStatusResult,
    sandbox_down,
    sandbox_status,
)
from .errors import SandboxDownError, SandboxError, SandboxUpError
from .find import (
    SANDBOX_ID_LABEL,
    SANDBOX_LABEL,
    SANDBOX_RUN_LABEL,
    find_sandbox_cubes,
    sandbox_owner_id,
)
from .handle import Sandbox
from .hash import HASH_PREFIX, canonical_json, hash_inputs, spec_hash
from .load import load_spec_file, read_baked_file
from .parse import parse_spec_text
from .remote import RemoteCommandError
from .secret import (
    ResolvedSecrets,
    Secret,
    SecretsError,
    mask_secrets,
    render_env_file,
    resolve_secrets,
    secret_sources,
)
from .template import (
    DEFAULT_MAX_TEMPLATE_AGE,
    BuildFatal,
    KeptBuilder,
    PrunedBuilder,
    SandboxPruneResult,
    SkippedBuilder,
    TemplateOutcome,
    delete_cube_with_retry,
    prepare_template,
    sandbox_prune,
)
from .types import (
    ReadyCheck,
    ResolvedSecret,
    SandboxSpec,
    SpecError,
    SpecFile,
    SpecIssue,
    SpecPort,
    ValidatedSpec,
)
from .up import SandboxUpResult, UpEvent, UpOutput, create_kwargs, public_key_of, sandbox_up
from .validate import SCHEMA_URL, SPEC_VERSION, spec_schema, validate_spec

__all__ = [
    "BUILDER_ID_LABEL",
    "BUILDER_LABEL",
    "DEFAULT_MAX_TEMPLATE_AGE",
    "DEFAULT_MAX_TEMPLATE_AGE_DAYS",
    "HASH_PREFIX",
    "RESERVED_BUILDER_LABELS",
    "SANDBOX_ID_LABEL",
    "SANDBOX_RUN_LABEL",
    "SANDBOX_LABEL",
    "SCHEMA_URL",
    "SPEC_HASH_LABEL",
    "SPEC_VERSION",
    "BuildFatal",
    "DockerfileError",
    "DockerfileSetup",
    "DownAction",
    "DownSkip",
    "KeptBuilder",
    "ParsedDockerfile",
    "PortStatus",
    "PrunedBuilder",
    "ReadyCheck",
    "RemoteCommandError",
    "ResolvedSecret",
    "ResolvedSecrets",
    "Sandbox",
    "SandboxDownError",
    "SandboxDownResult",
    "SandboxError",
    "SandboxPruneResult",
    "SandboxSpec",
    "SandboxStatusCube",
    "SandboxStatusResult",
    "SandboxUpError",
    "SandboxUpResult",
    "Secret",
    "SecretsError",
    "SkippedBuilder",
    "SpecError",
    "SpecFile",
    "SpecIssue",
    "SpecPort",
    "TemplateOutcome",
    "UpEvent",
    "UpOutput",
    "ValidatedSpec",
    "apply_dockerfile",
    "builder_owner_id",
    "canonical_json",
    "delete_cube_with_retry",
    "dockerfile_to_setup",
    "create_kwargs",
    "find_sandbox_cubes",
    "hash_inputs",
    "is_owned_builder",
    "load_spec_file",
    "looks_like_secret_name",
    "mask_secrets",
    "owned_builder_hash",
    "parse_dockerfile",
    "parse_spec_text",
    "prepare_template",
    "public_key_of",
    "read_baked_file",
    "render_env_file",
    "resolve_secrets",
    "sandbox_down",
    "sandbox_owner_id",
    "sandbox_prune",
    "sandbox_status",
    "sandbox_up",
    "secret_sources",
    "spec_hash",
    "spec_schema",
    "validate_spec",
]
