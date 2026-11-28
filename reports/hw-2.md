## Demonstrating DVC status

(copied commands and their results from my terminal)

### DVC DAG

```
uv run dvc dag          (base)
```
```
  +----------+
  | get_data |
  +----------+
        *
        *
        *
+--------------+
| prepare_data |
+--------------+
```
### Remote
```
uv run dvc remote list  (base)
local   /home/hoshicasia/dvc-storage    (default)
```
```
cat .dvc/config         (base)
```
```
[core]
    remote = local
['remote "local"']
    url = ../../dvc-storage
```
### Status

```
uv run dvc status       (base)
```
```
Data and pipelines are up to date.
```
```
uv run dvc status -c    (base)
```
```
Cache and remote 'local' are in sync.
```
### Recovering 2 versions of data

#### data-v1

```
git checkout data-v1    (base)
Note: switching to 'data-v1'.

You are in 'detached HEAD' state. You can look around, make experimental
changes and commit them, and you can discard any commits you make in this
state without impacting any branches by switching back to a branch.

If you want to create a new branch to retain commits you create, you may
do so (now or later) by using -c with the switch command. Example:

  git switch -c <new-branch-name>

Or undo this operation with:

  git switch -

Turn off this advice by setting config variable advice.detachedHead to false

HEAD is now at 3e2996a Add dataset with basic features
```

```
uv run dvc pull    (base)
Collecting                                           |2.00 [00:00,  302entry/s]
Fetching
Building workspace index                            |5.00 [00:00, 1.41kentry/s]
Comparing indexes                                   |6.00 [00:00, 2.05kentry/s]
Applying changes                                     |1.00 [00:00,   574file/s]
M       data/processed/gallstone.csv
1 file modified
```
```
cat params.yaml    (base)
```
```
prepare:
  feature_set: basic
```

#### data-v2

```
git checkout data-v2
```
```
Previous HEAD position was 3e2996a Add dataset with basic features
HEAD is now at d05f670 Add dataset with all features
```

```
uv run dvc pull    (base)
```
```
Collecting                                           |2.00 [00:00,  375entry/s]
Fetching
Building workspace index                            |5.00 [00:00, 1.19kentry/s]
Comparing indexes                                   |6.00 [00:00, 1.70kentry/s]
Applying changes                                     |1.00 [00:00,   561file/s]
M       data/processed/gallstone.csv
1 file modified
```
```
cat params.yaml    (base)
```
```
prepare:
  feature_set: full
```
