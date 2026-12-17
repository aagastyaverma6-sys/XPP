"""
random - Pseudo-Random Numbers, Distributions, UUIDs & Crypto Tokens for X++ v0.5.0
"""

import random as _rand
import secrets as _sec
import uuid as _uuid
from . import XModule


def random():
    return _rand.random()


def seed(a=None):
    _rand.seed(a)


def randint(a, b):
    return _rand.randint(a, b)


def randrange(start, stop=None, step=1):
    return _rand.randrange(start, stop, step)


def uniform(a, b):
    return _rand.uniform(a, b)


def gauss(mu=0.0, sigma=1.0):
    return _rand.gauss(mu, sigma)


def triangular(low=0.0, high=1.0, mode=None):
    return _rand.triangular(low, high, mode)


def choice(seq):
    return _rand.choice(seq)


def choices(population, weights=None, k=1):
    return _rand.choices(population, weights=weights, k=k)


def weighted_choice(population, weights):
    return _rand.choices(population, weights=weights, k=1)[0]


def shuffle(x):
    _rand.shuffle(x)
    return x


def shuffle_copy(x):
    copy = list(x)
    _rand.shuffle(copy)
    return copy


def sample(population, k):
    return _rand.sample(population, k)


def uuid4():
    return str(_uuid.uuid4())


def token_hex(nbytes=16):
    return _sec.token_hex(nbytes)


def token_urlsafe(nbytes=16):
    return _sec.token_urlsafe(nbytes)


def coin_flip(p=0.5):
    return _rand.random() < p


def dice(sides=6, count=1):
    return [_rand.randint(1, sides) for _ in range(count)] if count > 1 else _rand.randint(1, sides)


EXPORT = XModule(
    "random",
    random=random, seed=seed, randint=randint, randrange=randrange,
    uniform=uniform, gauss=gauss, triangular=triangular,
    choice=choice, choices=choices, weighted_choice=weighted_choice,
    shuffle=shuffle, shuffle_copy=shuffle_copy, sample=sample,
    uuid4=uuid4, token_hex=token_hex, token_urlsafe=token_urlsafe,
    coin_flip=coin_flip, dice=dice,
)
