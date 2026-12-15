"""Consumed directory queries against the publisher's own physical effects.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from cProfile import Profile
from pathlib import Path
from pstats import Stats
from typing import Literal

import flext_infra
import pytest

import tests
from tests import c, m, p


class TestsFlextCliAtomicDirectoryQueries:
    """Reprove a queried directory only where its existence depends on a receipt."""

    @staticmethod
    @pytest.mark.parametrize("root_count", [1, 2])
    def test_fragment_verification_observes_each_root_once_per_invocation(
        tmp_path: Path, root_count: int
    ) -> None:
        """Real profiler records prove reuse without retaining stale observations."""
        roots = tuple(tmp_path / f"root-{index}" for index in range(root_count))
        names = tuple(f"candidate-{index}" for index in range(24))
        predicates: tuple[Literal["exists", "isfile", "isdir"], ...] = (
            "exists",
            "isfile",
            "isdir",
        )
        fragments: list[p.Cli.AtomicDirectoryInventory] = []
        for root in roots:
            root.mkdir()
            (root / names[0]).mkdir()
            (root / names[1]).write_text("fixture", encoding=c.DEFAULT_ENCODING)
            inventory = tests.tm.ok(
                tests.u.Cli.atomic_inventory_physical_directory(root)
            )
            fragments.extend(
                m.Cli.AtomicDirectoryInventory.model_validate({
                    "root": inventory.root,
                    "entries": inventory.entries,
                    "queries": ((name, predicate),),
                })
                for name in names
                for predicate in predicates
            )
        with Profile() as first:
            tests.tm.that(
                tests.tm.ok(
                    tests.u.Cli.atomic_verify_directory_queries(tuple(fragments), ())
                ),
                eq=True,
            )
        tests.tm.that(
            Stats(first)
            .get_stats_profile()
            .func_profiles["inventory_physical_directory"]
            .ncalls,
            eq=str(len(roots)),
        )

        (roots[-1] / names[-1]).mkdir()
        with (
            Profile() as second,
            flext_infra.FlextInfraTestRunner.nodes.raises(
                ValueError, match="source directory query changed"
            ),
        ):
            tests.u.Cli.atomic_verify_directory_queries(tuple(fragments), ())
        tests.tm.that(
            Stats(second)
            .get_stats_profile()
            .func_profiles["inventory_physical_directory"]
            .ncalls,
            eq=str(len(roots)),
        )

    @staticmethod
    def test_shared_boundary_observes_each_root_once_across_verifications(
        tmp_path: Path,
    ) -> None:
        """One verification boundary lists every physical directory exactly once."""
        roots = tuple(tmp_path / f"root-{index}" for index in range(2))
        names = ("alpha", "beta", "gamma")
        fragments: list[p.Cli.AtomicDirectoryInventory] = []
        for root in roots:
            root.mkdir()
            for name in names:
                (root / name).mkdir()
            inventory = tests.tm.ok(
                tests.u.Cli.atomic_inventory_physical_directory(root)
            )
            fragments.extend(
                inventory.model_copy(update={"queries": ((name, "isdir"),)})
                for name in names
            )
        shared = m.Cli.AtomicDirectoryObservations()
        with Profile() as bounded:
            for fragment in fragments:
                tests.tm.that(
                    tests.tm.ok(
                        tests.u.Cli.atomic_verify_directory_queries(
                            (fragment,), (), observations=shared
                        )
                    ),
                    eq=True,
                )
        tests.tm.that(
            Stats(bounded)
            .get_stats_profile()
            .func_profiles["inventory_physical_directory"]
            .ncalls,
            eq=str(len(roots)),
        )
        with Profile() as independent:
            for fragment in fragments:
                tests.tm.that(
                    tests.tm.ok(
                        tests.u.Cli.atomic_verify_directory_queries((fragment,), ())
                    ),
                    eq=True,
                )
        tests.tm.that(
            Stats(independent)
            .get_stats_profile()
            .func_profiles["inventory_physical_directory"]
            .ncalls,
            eq=str(len(roots) * len(names)),
        )

    @staticmethod
    def test_boundary_observation_is_fixed_at_its_first_capture(
        tmp_path: Path,
    ) -> None:
        """One boundary observes each physical directory exactly once."""
        root = tmp_path / "root"
        root.mkdir()
        (root / "candidate").mkdir()
        original = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(root))
        fragment = original.model_copy(
            update={"queries": (("candidate", "isdir"),), "membership_queried": True}
        )
        shared = m.Cli.AtomicDirectoryObservations()
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_verify_directory_queries(
                    (fragment,), (), observations=shared
                )
            ),
            eq=True,
        )
        (root / "extra").mkdir()
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_verify_directory_queries(
                    (fragment,), (), observations=shared
                )
            ),
            eq=True,
        )
        fresh = m.Cli.AtomicDirectoryObservations()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory membership changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (fragment,), (), observations=fresh
            )

    @staticmethod
    @pytest.mark.parametrize("name", ["extra", ".extra", "__pycache__"])
    def test_shared_boundary_detects_membership_change(
        tmp_path: Path, name: str
    ) -> None:
        """A membership change is rejected with the same message in both modes."""
        (tmp_path / "candidate").mkdir()
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        fragment = original.model_copy(
            update={"queries": (("candidate", "isdir"),), "membership_queried": True}
        )
        (tmp_path / name).mkdir()
        shared = m.Cli.AtomicDirectoryObservations()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory membership changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (fragment,), (), observations=shared
            )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory membership changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries((fragment,), ())

    @staticmethod
    def test_shared_boundary_detects_replaced_inode(tmp_path: Path) -> None:
        """A replaced directory keeps the same physical identity failure."""
        root = tmp_path / "root"
        root.mkdir()
        (root / "candidate").mkdir()
        original = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(root))
        fragment = original.model_copy(update={"queries": (("candidate", "isdir"),)})
        root.rename(tmp_path / "moved")
        root.mkdir()
        (root / "candidate").mkdir()
        shared = m.Cli.AtomicDirectoryObservations()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory physical identity changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (fragment,), (), observations=shared
            )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory physical identity changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries((fragment,), ())

    @staticmethod
    def test_shared_boundary_rejects_symlink_alias(tmp_path: Path) -> None:
        """A queried physical alias is rejected in both modes."""
        (tmp_path / "target").mkdir()
        (tmp_path / "alias").symlink_to(tmp_path / "target", target_is_directory=True)
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        fragment = original.model_copy(update={"queries": (("alias", "isdir"),)})
        shared = m.Cli.AtomicDirectoryObservations()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            OSError, match="physical alias"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (fragment,), (), observations=shared
            )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            OSError, match="physical alias"
        ):
            tests.u.Cli.atomic_verify_directory_queries((fragment,), ())

    @staticmethod
    def _verification_outcome(
        fragment: p.Cli.AtomicDirectoryInventory,
        *,
        shared: bool,
    ) -> tuple[str, str]:
        """Return the verification outcome kind and its diagnostic message.

        Returns:
            The outcome kind and the message it carries.

        """
        observations = m.Cli.AtomicDirectoryObservations()
        try:
            verified = tests.u.Cli.atomic_verify_directory_queries(
                (fragment,), (), observations=observations if shared else None
            )
        except (OSError, ValueError) as exc:
            return type(exc).__name__, str(exc)
        return "ok", str(tests.tm.ok(verified))

    def test_shared_boundary_matches_independent_verification(
        self,
        tmp_path: Path,
    ) -> None:
        """One boundary and independent verifications agree on every outcome."""
        (tmp_path / "candidate").mkdir()
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        clean = original.model_copy(
            update={"queries": (("candidate", "isdir"),), "membership_queried": True}
        )
        (tmp_path / "extra").mkdir()
        drifted = original.model_copy(
            update={"queries": (("candidate", "isdir"),), "membership_queried": True}
        )
        for fragment in (clean, drifted):
            tests.tm.that(
                self._verification_outcome(fragment, shared=True),
                eq=self._verification_outcome(fragment, shared=False),
            )

    @staticmethod
    def test_later_conflicting_fragment_cannot_be_masked(tmp_path: Path) -> None:
        """An agreeing first receipt cannot excuse a later negative election."""
        name = "candidate"
        absent = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(tmp_path))
        negative = m.Cli.AtomicDirectoryInventory.model_validate({
            "root": absent.root,
            "entries": absent.entries,
            "queries": ((name, "isdir"),),
        })
        (tmp_path / name).mkdir()
        present = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(tmp_path))
        positive = m.Cli.AtomicDirectoryInventory.model_validate({
            "root": present.root,
            "entries": present.entries,
            "queries": ((name, "isdir"),),
        })

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory query changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (positive, positive, negative), ()
            )

    @staticmethod
    @pytest.mark.parametrize("shared", [False, True])
    @pytest.mark.parametrize("membership", [False, True])
    def test_merged_queries_preserve_each_original_predicate(
        tmp_path: Path, *, shared: bool, membership: bool
    ) -> None:
        """Shared and independently captured inventories merge the same selectors."""
        (tmp_path / "source").mkdir()
        (tmp_path / "module.py").write_text("", encoding=c.DEFAULT_ENCODING)
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        incoming = (
            original
            if shared
            else tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(tmp_path))
        )
        previous = original.model_copy(
            update={
                "queries": (("source", "isdir"),),
                "membership_queried": membership,
            }
        )
        following = incoming.model_copy(
            update={"queries": (("module.py", "isfile"), ("missing", "exists"))}
        )
        directories, topology = tests.u.Cli.atomic_merge_directory_query_receipts(
            (previous, following), ()
        )
        tests.tm.that(topology, empty=True)
        tests.tm.that(directories[0].membership_queried, eq=membership)
        tests.tm.that(
            directories[0].queries,
            eq=tuple(sorted({*previous.queries, *following.queries})),
        )
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_verify_directory_queries(directories, topology)
            ),
            eq=True,
        )

    @staticmethod
    def test_accumulated_queries_reject_a_later_observation(tmp_path: Path) -> None:
        """Deferred selector union still checks queries added by earlier fragments."""
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        first = original.model_copy(update={"queries": (("first", "exists"),)})
        second = original.model_copy(update={"queries": (("later", "isdir"),)})
        (tmp_path / "later").mkdir()
        incoming = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="query epochs disagree"
        ):
            tests.u.Cli.atomic_merge_directory_query_receipts(
                (first, second, incoming), ()
            )

    @staticmethod
    def test_query_union_preserves_order_and_deduplicates_selectors(
        tmp_path: Path,
    ) -> None:
        """Unordered repeated selectors merge into one verifiable ordered union."""
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        queries: tuple[tuple[str, Literal["exists", "isfile", "isdir"]], ...] = tuple(
            (f"candidate-{index:03}", "exists") for index in range(128)
        )
        fragments = tuple(
            m.Cli.AtomicDirectoryInventory.model_validate({
                "root": original.root,
                "entries": original.entries,
                "queries": (query,),
                "membership_queried": original.membership_queried,
                "membership_queries": original.membership_queries,
            })
            for query in reversed(queries)
        )
        directories, topology = tests.u.Cli.atomic_merge_directory_query_receipts(
            (*fragments, *fragments),
            (),
        )
        tests.tm.that(len(directories), eq=1)
        tests.tm.that(topology, eq=())
        tests.tm.that(directories[0].queries, eq=queries)
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_verify_directory_queries(directories, topology)
            ),
            eq=True,
        )
        (tmp_path / queries[-1][0]).mkdir()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory query changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(directories, topology)

    @staticmethod
    def test_repeated_directory_queries_preserve_the_elected_receipt(
        tmp_path: Path,
    ) -> None:
        """Merging a subset must not replace an unchanged immutable observation."""
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        receipt = original.model_copy(
            update={"queries": (("source", "isdir"),), "membership_queried": True}
        )
        directories, _ = tests.u.Cli.atomic_merge_directory_query_receipts(
            (receipt, receipt, original), ()
        )
        tests.tm.that(directories[0] is receipt, truth=True)

    @staticmethod
    def test_repeated_ancestry_queries_preserve_the_elected_receipt(
        tmp_path: Path,
    ) -> None:
        """Repeated topology selectors do not allocate replacement chain plans."""
        original = tests.tm.ok(
            tests.u.Cli.atomic_plan_directory_chain(tmp_path / "absent")
        )
        receipt = original.model_copy(
            update={"queries": (("source", "isdir"),), "membership_queried": True}
        )
        _, topology = tests.u.Cli.atomic_merge_directory_query_receipts(
            (), (receipt, receipt, original)
        )
        tests.tm.that(topology[0] is receipt, truth=True)

    @staticmethod
    def test_independent_membership_epochs_still_reject_new_children(
        tmp_path: Path,
    ) -> None:
        """A shared-receipt fast path never excuses independent membership drift."""
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        previous = original.model_copy(update={"membership_queried": True})
        (tmp_path / "new_child").mkdir()
        incoming = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="membership epochs disagree"
        ):
            tests.u.Cli.atomic_merge_directory_query_receipts(
                (previous, previous, incoming),
                (),
            )

    @staticmethod
    def test_shared_inventory_still_rejects_a_queried_alias(tmp_path: Path) -> None:
        """Sharing an inventory never authorizes querying a physical alias."""
        (tmp_path / "target").mkdir()
        (tmp_path / "alias").symlink_to(tmp_path / "target", target_is_directory=True)
        original = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        queried = original.model_copy(update={"queries": (("alias", "isdir"),)})
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            OSError, match="physical alias"
        ):
            tests.u.Cli.atomic_merge_directory_query_receipts((queried, queried), ())


class TestsFlextCliAtomicDirectoryPhysicalBoundaries:
    """Authenticate directory anchors, mounted ancestry and causal IO failures."""

    @staticmethod
    def test_filesystem_root_is_a_directory_not_a_file(tmp_path: Path) -> None:
        """Directory election authenticates anchors without authorizing file IO."""
        root = Path(tmp_path.anchor)
        inventory = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(root))

        tests.tm.that(inventory.root.path, eq=root)
        tests.tm.that(inventory.root.kind, eq="directory")
        tests.tm.that(
            (inventory.root.parent_device, inventory.root.parent_inode),
            eq=(inventory.root.device, inventory.root.inode),
        )
        tests.tm.that(
            tests.u.Cli.atomic_directory_query_value(
                inventory, tmp_path.parts[1], "exists"
            ),
            eq=True,
        )
        tests.tm.that(
            tests.u.Cli.atomic_read_binary_file_state(root, required=True).failure,
            eq=True,
        )
        tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(root).failure)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="manifest root path"
        ):
            m.Cli.AtomicPhysicalTreeManifest(root=inventory.root)

    @staticmethod
    @pytest.mark.parametrize("kind", ["file", "symlink"])
    def test_filesystem_anchor_cannot_be_a_leaf(
        tmp_path: Path, kind: Literal["file", "symlink"]
    ) -> None:
        """Allowing physical directory anchors never admits invented leaf states."""
        inventory = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(Path(tmp_path.anchor))
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="path must be absolute and normalized"
        ):
            m.Cli.AtomicPhysicalTreeEntry.model_validate(
                inventory.root.model_dump() | {"kind": kind}
            )

    @staticmethod
    def test_directory_elections_authenticate_mounted_ancestors(tmp_path: Path) -> None:
        """Read-only ancestry election records mount facts, never cleanup authority."""
        directory = next(
            (
                candidate
                for candidate in (tmp_path, *tmp_path.parents)
                if candidate.stat().st_dev != candidate.parent.stat().st_dev
            ),
            tmp_path,
        )
        inventory = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(directory)
        )
        observed = directory.stat()
        tests.tm.that(inventory.root.device, eq=observed.st_dev)
        tests.tm.that(inventory.root.inode, eq=observed.st_ino)
        tests.tm.that(inventory.root.parent_device, eq=directory.parent.stat().st_dev)
        if observed.st_dev != inventory.root.parent_device:
            tests.tm.ok(tests.u.Cli.atomic_inventory_physical_tree(directory).failure)

    @staticmethod
    @pytest.mark.parametrize("boundary", ["device", "mount"])
    def test_directory_election_cannot_become_cross_boundary_cleanup(
        tmp_path: Path, boundary: Literal["device", "mount"]
    ) -> None:
        """Physical facts can describe a mount without authorizing its destruction."""
        inventory = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        transition = (
            {"parent_device": inventory.root.device + 1}
            if boundary == "device"
            else {"parent_mount_id": inventory.root.mount_id + 1}
        )
        root = m.Cli.AtomicPhysicalTreeEntry.model_validate(
            inventory.root.model_dump() | transition
        )
        tests.tm.that(
            m.Cli.AtomicDirectoryInventory.model_validate({"root": root}).root, eq=root
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=f"parent {boundary}"
        ):
            m.Cli.AtomicPhysicalTreeManifest(root=root)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @pytest.mark.parametrize("failure", ["io", "interrupt"])
    def test_inventory_and_lineage_failures_keep_their_causes(
        tmp_path: Path, failure: Literal["io", "interrupt"]
    ) -> None:
        """A real parent move must not replace an operation error or cancellation."""
        project = Path(__file__).resolve().parents[2]
        outcome = tests.tm.ok(
            tests.u.Cli.run(
                (
                    sys.executable,
                    "-E",
                    "-m",
                    "tests.fixtures.atomic_inventory_consumer",
                    str(tmp_path),
                    failure,
                ),
                m.Cli.RunRequest(cwd=project, check=False),
            ),
        )
        tests.tm.that(
            tests.u.Cli.process_succeeded(outcome.outcome), eq=True, msg=outcome.stderr
        )
        tests.tm.that(outcome.stderr, eq="")


class TestsFlextCliAtomicDirectoryPublicationQueries:
    """Bind consumed directory queries to real publication receipts."""

    @staticmethod
    def test_declared_membership_selection_preserves_full_query_authority(
        tmp_path: Path,
    ) -> None:
        """Selected membership ignores only its declared names, never another query."""
        physical = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        selected = physical.model_copy(update={"membership_queries": (("outside",),)})
        (tmp_path / "outside").mkdir()
        observed = tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(tmp_path)
        )
        selected_after = observed.model_copy(
            update={"membership_queries": (("outside",),)}
        )
        merged, _ = tests.u.Cli.atomic_merge_directory_query_receipts(
            (selected, selected_after), ()
        )
        authority = m.Cli.AtomicDirectoryQueryEffects(membership_policy=("outside",))
        tests.tm.ok(
            tests.u.Cli.atomic_verify_directory_queries(
                merged, (), publications=authority
            )
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="differs from admitted policy"
        ):
            tests.u.Cli.atomic_verify_directory_queries(merged, ())
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="differs from admitted policy"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (
                    selected.model_copy(
                        update={"membership_queries": (("admitted.py", "outside"),)}
                    ),
                ),
                (),
                publications=authority,
            )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="membership epochs disagree"
        ):
            tests.u.Cli.atomic_merge_directory_query_receipts(
                (
                    physical.model_copy(update={"membership_queried": True}),
                    selected_after,
                ),
                (),
            )
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="membership changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (selected.model_copy(update={"membership_queried": True}),),
                (),
                publications=authority,
            )
        (tmp_path / "admitted.py").write_text("", encoding=c.DEFAULT_ENCODING)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="membership changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                merged, (), publications=authority
            )

    @staticmethod
    def _queried(root: Path, name: str) -> p.Cli.AtomicDirectoryInventory:
        """Capture ``root`` with one consumed ``isdir`` query and its membership.

        Returns:
            The physical inventory carrying the consumed selectors.

        """
        return tests.tm.ok(
            tests.u.Cli.atomic_inventory_physical_directory(root)
        ).model_copy(
            update={"queries": ((name, "isdir"),), "membership_queried": True},
        )

    @staticmethod
    def _publish(
        path: Path,
    ) -> tuple[p.Cli.AtomicFileState, p.Cli.AtomicFileState]:
        """Publish one new file and return its before/after physical states.

        Returns:
            The absent preimage and the published state of ``path``.

        """
        before = tests.tm.ok(tests.u.Cli.atomic_read_binary_file_state(path))
        tests.tm.ok(
            tests.u.Cli.atomic_write_text_file(
                path,
                "VALUE = 1\n",
                durability=c.Cli.WriteDurability.SCRATCH,
            ),
        )
        return before, tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_state(path, required=True)
        )

    def test_publication_under_preexisting_directory_needs_no_receipt(
        self,
        tmp_path: Path,
    ) -> None:
        """A directory the preimage held keeps its existence without a receipt."""
        source = tmp_path / "src"
        source.mkdir()
        inventory = self._queried(tmp_path, "src")
        publication = self._publish(source / "module.py")

        verified = tests.u.Cli.atomic_verify_directory_queries(
            (inventory,),
            (),
            publications=(publication,),
        )

        tests.tm.ok(tests.tm.ok(verified))

    def test_directory_appearing_without_receipt_fails_loud(
        self,
        tmp_path: Path,
    ) -> None:
        """A directory absent from the preimage must be the publisher's own."""
        inventory = self._queried(tmp_path, "fresh")
        fresh = tmp_path / "fresh"
        fresh.mkdir()
        publication = self._publish(fresh / "module.py")

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="lacks its original publication"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (inventory,),
                (),
                publications=(publication,),
            )

    def test_own_directory_creation_binds_to_its_receipt(
        self,
        tmp_path: Path,
    ) -> None:
        """A directory the publisher created verifies through its own receipt."""
        inventory = self._queried(tmp_path, "fresh")
        created = tests.tm.ok(
            tests.u.Cli.atomic_create_empty_directory_guarded(
                tests.u.atomic_directory_snapshot(tmp_path / "fresh"),
                permission_mode=0o700,
            ),
        )
        publication = self._publish(tmp_path / "fresh" / "module.py")

        verified = tests.u.Cli.atomic_verify_directory_queries(
            (inventory,),
            (),
            publications=(publication,),
            directory_publications=(created,),
        )

        tests.tm.ok(tests.tm.ok(verified))

    def test_created_directory_replacement_rejects_the_original_receipt(
        self,
        tmp_path: Path,
    ) -> None:
        """A replacement inode cannot inherit the original publisher's birth."""
        inventory = self._queried(tmp_path, "fresh")
        fresh = tmp_path / "fresh"
        created = tests.tm.ok(
            tests.u.Cli.atomic_create_empty_directory_guarded(
                tests.u.atomic_directory_snapshot(fresh),
                permission_mode=0o700,
            ),
        )
        fresh.rename(tmp_path / "retired")
        fresh.mkdir()
        publication = self._publish(fresh / "module.py")

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="lacks its original publication"
        ):
            tests.u.Cli.atomic_verify_directory_queries(
                (inventory,),
                (),
                publications=(publication,),
                directory_publications=(created,),
            )

    def test_preexisting_directory_replaced_by_file_rejects_the_query(
        self,
        tmp_path: Path,
    ) -> None:
        """A preexisting name cannot keep its directory predicate after replacement."""
        source = tmp_path / "src"
        source.mkdir()
        inventory = self._queried(tmp_path, "src")
        source.rename(tmp_path / "retired")
        source.write_text("replacement\n", encoding="utf-8")

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory query changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries((inventory,), ())

    def test_unpublished_child_rejects_consumed_membership(
        self,
        tmp_path: Path,
    ) -> None:
        """An unchanged directory predicate does not excuse new queried membership."""
        (tmp_path / "src").mkdir()
        inventory = self._queried(tmp_path, "src")
        (tmp_path / "unpublished.py").write_text("VALUE = 1\n", encoding="utf-8")

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory membership changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries((inventory,), ())

    @pytest.mark.parametrize("predicate", ["exists", "isdir"])
    def test_neighboring_name_is_not_a_publication_ancestor(
        self,
        tmp_path: Path,
        predicate: Literal["exists", "isdir"],
    ) -> None:
        """Lexical ancestors never admit a sibling with a shared name prefix."""
        neighbor = tmp_path / "source-extra"
        neighbor.mkdir()
        inventory = self._queried(tmp_path, "source").model_copy(
            update={
                "queries": (("source", predicate),),
                "membership_queried": False,
            },
        )
        publication = self._publish(neighbor / "module.py")
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_verify_directory_queries(
                    (inventory,), (), publications=(publication,)
                ),
            ),
            eq=True,
        )

    @pytest.mark.parametrize("child_name", ["package", "package-extra"])
    def test_absent_parent_query_preserves_exact_publication_ancestry(
        self,
        tmp_path: Path,
        child_name: str,
    ) -> None:
        """A gained parent retains exact queries and original directory receipts."""
        root = tmp_path / "fresh"
        topology = tests.tm.ok(
            tests.u.Cli.atomic_plan_directory_chain(root)
        ).model_copy(
            update={"queries": (("package", "isdir"),)},
        )
        created_root = tests.tm.ok(
            tests.u.Cli.atomic_create_empty_directory_guarded(
                tests.u.atomic_directory_snapshot(root), permission_mode=0o700
            ),
        )
        child = root / child_name
        created_child = tests.tm.ok(
            tests.u.Cli.atomic_create_empty_directory_guarded(
                tests.u.atomic_directory_snapshot(child), permission_mode=0o700
            ),
        )
        publication = self._publish(child / "module.py")
        tests.tm.that(
            tests.tm.ok(
                tests.u.Cli.atomic_verify_directory_queries(
                    (),
                    (topology,),
                    publications=(publication,),
                    directory_publications=(created_root, created_child),
                ),
            ),
            eq=True,
        )

    @pytest.mark.parametrize("replacement", ["root", "parent"])
    def test_replaced_physical_identity_rejects_unchanged_membership(
        self,
        tmp_path: Path,
        replacement: str,
    ) -> None:
        """Equal names and kinds do not authorize a replaced root or ancestor."""
        parent = tmp_path / "parent"
        parent.mkdir()
        source = parent / "source"
        source.mkdir()
        (source / "child").mkdir()
        inventory = self._queried(source, "child")
        if replacement == "root":
            source.rename(parent / "retired")
            source.mkdir()
            (source / "child").mkdir()
        else:
            retired = parent.rename(tmp_path / "retired")
            parent.mkdir()
            (retired / source.name).rename(source)

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="source directory physical identity changed"
        ):
            tests.u.Cli.atomic_verify_directory_queries((inventory,), ())


class TestsFlextCliAtomicDirectoryListedElections:
    """A listed child is elected by identity, never by its own volatile contents."""

    @staticmethod
    def _entry(root: Path, name: str) -> p.Cli.AtomicDirectoryName:
        inventory = tests.tm.ok(tests.u.Cli.atomic_inventory_physical_directory(root))
        return next(entry for entry in inventory.entries if entry.name == name)

    @classmethod
    def test_child_content_change_keeps_its_election(cls, tmp_path: Path) -> None:
        """Adding a file inside a listed directory leaves its entry unchanged."""
        (tmp_path / "child").mkdir()
        before = cls._entry(tmp_path, "child")
        (tmp_path / "child" / "x").write_text("x", encoding=c.DEFAULT_ENCODING)
        after = cls._entry(tmp_path, "child")
        tests.tm.that(after, eq=before)
        tests.tm.that(after.kind, eq="directory")

    @classmethod
    def test_replaced_child_changes_its_election(cls, tmp_path: Path) -> None:
        """A new directory under the same name is a different inode."""
        child = tmp_path / "child"
        child.mkdir()
        before = cls._entry(tmp_path, "child")
        child.rename(tmp_path / "retired")
        child.mkdir()
        tests.tm.that(cls._entry(tmp_path, "child").version_key != before.version_key)

    @classmethod
    def test_child_mode_change_changes_its_election(cls, tmp_path: Path) -> None:
        """A permission change is observable through the election key."""
        child = tmp_path / "child"
        child.mkdir()
        child.chmod(0o755)
        before = cls._entry(tmp_path, "child")
        child.chmod(0o700)
        tests.tm.that(cls._entry(tmp_path, "child").version_key != before.version_key)

    @classmethod
    def test_symlink_child_keeps_the_full_key(cls, tmp_path: Path) -> None:
        """A symlink to a directory stays a symlink with the complete version key."""
        (tmp_path / "target").mkdir()
        (tmp_path / "link").symlink_to(tmp_path / "target", target_is_directory=True)
        link = cls._entry(tmp_path, "link")
        directory = cls._entry(tmp_path, "target")
        tests.tm.that(link.kind, eq="symlink")
        tests.tm.that(len(link.version_key), gt=len(directory.version_key))

    @classmethod
    def test_file_child_keeps_the_full_state_key(cls, tmp_path: Path) -> None:
        """A regular file keeps exactly the version key the file owner records."""
        path = tmp_path / "data.txt"
        path.write_bytes(b"data")
        receipt = tests.tm.ok(
            tests.u.Cli.atomic_read_binary_file_receipt(path, required=True)
        )
        entry = cls._entry(tmp_path, "data.txt")
        tests.tm.that(entry.kind, eq="file")
        tests.tm.that(entry.version_key, eq=receipt.version_key)
